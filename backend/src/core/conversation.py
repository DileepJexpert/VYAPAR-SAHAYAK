"""Conversation state machine with Redis + DB backup."""

import json
import logging
from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.core.auto_reply import OutgoingMessage
from src.core.bookkeeping import (
    get_contact_balance,
    get_credit_report,
    get_daily_summary,
    get_transaction_history,
    record_expense,
    record_payment_in,
    record_payment_out,
    record_purchase,
    record_sale,
)
from src.core.catalogue import add_product, find_product, get_low_stock_products, update_stock
from src.core.contacts import find_contact
from src.core.intent_classifier import classify_and_extract
from src.core.reminders import send_bulk_reminders, send_payment_reminder
from src.core.reports import (
    format_amount,
    format_credit_report,
    format_daily_summary,
    format_transaction_history,
)
from src.models import Business

logger = logging.getLogger(__name__)

POSITIVE_WORDS = {"haan", "ha", "yes", "sahi", "correct", "ok", "theek", "bilkul", "confirm"}
NEGATIVE_WORDS = {"nahi", "nah", "no", "cancel", "galat", "ruko", "band", "mat"}


class ConversationManager:
    def __init__(self, redis_client=None, db_session: AsyncSession = None):
        self.redis = redis_client
        self.db = db_session

    async def get_session(self, business_id: str, phone: str) -> dict | None:
        """Get active session from Redis."""
        if not self.redis:
            return None
        key = f"conv:{business_id}:{phone}"
        data = await self.redis.get(key)
        if data:
            return json.loads(data)
        return None

    async def save_session(self, business_id: str, phone: str, session: dict):
        """Save session to Redis with TTL."""
        if self.redis:
            key = f"conv:{business_id}:{phone}"
            await self.redis.set(
                key,
                json.dumps(session, default=str),
                ex=settings.CONVERSATION_TTL_SECONDS,
            )

    async def clear_session(self, business_id: str, phone: str):
        """Delete session."""
        if self.redis:
            key = f"conv:{business_id}:{phone}"
            await self.redis.delete(key)

    async def handle_message(
        self,
        session: dict | None,
        text: str,
        button_reply_id: str | None,
        business: Business,
        db: AsyncSession,
    ) -> list[OutgoingMessage]:
        """Main state machine handler."""
        phone = business.phone_number
        bid = str(business.id)

        # Check for cancel
        if text and text.lower().strip() in NEGATIVE_WORDS and session and session.get("state") != "IDLE":
            await self.clear_session(bid, phone)
            return [OutgoingMessage(to=phone, text="❌ Cancel kar diya.")]

        # Check for confirmation via button
        if button_reply_id == "confirm":
            text_lower = "confirm"
        elif button_reply_id == "cancel":
            await self.clear_session(bid, phone)
            return [OutgoingMessage(to=phone, text="❌ Cancel kar diya.")]
        else:
            text_lower = (text or "").lower().strip()

        if session and session.get("state", "IDLE") != "IDLE":
            return await self._continue_session(session, text, text_lower, button_reply_id, business, db)

        # New message — classify intent
        classification = await classify_and_extract(text)
        intent = classification.intent
        entities = classification.entities

        from src.ai.prompts import HELP_RESPONSE_HINDI

        # Handle intents that don't need confirmation
        if intent == "HELP":
            return [OutgoingMessage(to=phone, text=HELP_RESPONSE_HINDI)]

        if intent == "DAILY_SUMMARY":
            target = date.today()
            summary = await get_daily_summary(business.id, target, db)
            formatted = await format_daily_summary(summary)
            return [OutgoingMessage(to=phone, text=formatted)]

        if intent == "CREDIT_REPORT":
            report = await get_credit_report(business.id, db)
            formatted = await format_credit_report(report)
            return [OutgoingMessage(to=phone, text=formatted)]

        if intent == "CHECK_BALANCE":
            contact_name = entities.get("contact_name", "")
            if not contact_name:
                return [OutgoingMessage(to=phone, text="Kiska balance check karna hai? Naam batayein:")]
            result = await get_contact_balance(business.id, contact_name, db)
            if not result:
                return [OutgoingMessage(to=phone, text=f"❌ '{contact_name}' nahi mila.")]
            bal = format_amount(result.contact.running_balance)
            return [OutgoingMessage(to=phone, text=f"💰 {result.contact.name} ka balance: {bal}")]

        if intent == "TRANSACTION_HISTORY":
            contact_name = entities.get("contact_name", "")
            if not contact_name:
                return [OutgoingMessage(to=phone, text="Kiske transactions dekhne hain?")]
            txns = await get_transaction_history(business.id, contact_name, 10, db)
            formatted = await format_transaction_history(txns, contact_name)
            return [OutgoingMessage(to=phone, text=formatted)]

        if intent == "CHECK_STOCK":
            pname = entities.get("product_name", "")
            if not pname:
                return [OutgoingMessage(to=phone, text="Kaun sa product check karna hai?")]
            product = await find_product(business.id, pname, db)
            if not product or isinstance(product, list):
                return [OutgoingMessage(to=phone, text=f"❌ '{pname}' nahi mila.")]
            return [OutgoingMessage(
                to=phone,
                text=f"📦 {product.name}: {product.current_stock} {product.unit}\nPrice: {format_amount(product.selling_price)}",
            )]

        if intent == "SEND_BULK_REMINDER":
            result = await send_bulk_reminders(business.id, business.business_name, db=db)
            return [OutgoingMessage(
                to=phone,
                text=f"📩 {result.count_sent} logo ko reminder bheja, {result.count_no_phone} ka phone number nahi hai.",
            )]

        if intent == "UNKNOWN":
            return [OutgoingMessage(
                to=phone,
                text="🤔 Samajh nahi aaya. 'help' type karein features dekhne ke liye.",
            )]

        # Intents that need confirmation — check for missing fields
        missing = classification.missing_fields

        if missing:
            # Ask for first missing field
            session_data = {
                "state": f"AWAITING_{missing[0].upper()}",
                "intent": intent,
                "entities": entities,
                "missing": missing,
            }
            await self.save_session(bid, phone, session_data)
            prompts = {
                "contact_name": "Kiska naam hai?",
                "amount": "Kitne ka hai? (Amount in rupees):",
                "product_name": "Kaun sa product?",
                "quantity": "Kitna quantity?",
                "description": "Kya description hai?",
            }
            return [OutgoingMessage(to=phone, text=prompts.get(missing[0], f"{missing[0]} batayein:"))]

        # All fields present — ask for confirmation
        return await self._ask_confirmation(bid, phone, intent, entities, db)

    async def _continue_session(
        self, session: dict, text: str, text_lower: str,
        button_reply_id: str | None, business: Business, db: AsyncSession,
    ) -> list[OutgoingMessage]:
        """Continue an active conversation session."""
        phone = business.phone_number
        bid = str(business.id)
        state = session.get("state", "IDLE")
        entities = session.get("entities", {})
        intent = session.get("intent", "UNKNOWN")
        missing = session.get("missing", [])

        # Handle confirmation state
        if state == "AWAITING_CONFIRMATION":
            if text_lower in POSITIVE_WORDS or button_reply_id == "confirm":
                await self.clear_session(bid, phone)
                return await self._execute_action(intent, entities, business, db)
            if text_lower in NEGATIVE_WORDS or button_reply_id == "cancel":
                await self.clear_session(bid, phone)
                return [OutgoingMessage(to=phone, text="❌ Cancel kar diya.")]
            return [OutgoingMessage(
                to=phone,
                text="'Haan' ya 'Nahi' bolein, ya button dabayein.",
                message_type="buttons",
                buttons=[{"id": "confirm", "title": "✅ Sahi hai"}, {"id": "cancel", "title": "❌ Cancel"}],
            )]

        # Handle missing field states
        if state.startswith("AWAITING_"):
            field = state.replace("AWAITING_", "").lower()

            if field == "amount":
                try:
                    entities["amount"] = float(text.replace(",", "").strip())
                except ValueError:
                    return [OutgoingMessage(to=phone, text="Number mein batayein (e.g., 5000):")]
            elif field == "contact_name":
                entities["contact_name"] = text.strip()
            elif field == "product_name":
                entities["product_name"] = text.strip()
            elif field == "quantity":
                try:
                    entities["quantity"] = float(text.replace(",", "").strip())
                except ValueError:
                    return [OutgoingMessage(to=phone, text="Quantity number mein batayein:")]
            elif field == "description":
                entities["description"] = text.strip()
            elif field == "payment_mode":
                mode_map = {"cash": "cash", "naqad": "cash", "upi": "upi", "online": "upi",
                            "credit": "credit", "udhar": "credit", "baaki": "credit"}
                entities["payment_mode"] = mode_map.get(text_lower, "credit")
            else:
                entities[field] = text.strip()

            # Remove from missing
            if field in [m.lower() for m in missing]:
                missing = [m for m in missing if m.lower() != field]

            if missing:
                # Still fields missing
                next_field = missing[0]
                session["state"] = f"AWAITING_{next_field.upper()}"
                session["entities"] = entities
                session["missing"] = missing
                await self.save_session(bid, phone, session)
                prompts = {
                    "contact_name": "Kiska naam hai?",
                    "amount": "Kitne ka hai? (Amount in rupees):",
                    "product_name": "Kaun sa product?",
                    "quantity": "Kitna quantity?",
                    "description": "Kya description hai?",
                }
                return [OutgoingMessage(to=phone, text=prompts.get(next_field, f"{next_field} batayein:"))]

            # All fields collected — confirm
            return await self._ask_confirmation(bid, phone, intent, entities, db)

        await self.clear_session(bid, phone)
        return [OutgoingMessage(to=phone, text="🤔 Session expire ho gaya. Dobara bolein.")]

    async def _ask_confirmation(
        self, business_id: str, phone: str, intent: str, entities: dict, db: AsyncSession,
    ) -> list[OutgoingMessage]:
        """Format and send confirmation message."""
        session_data = {
            "state": "AWAITING_CONFIRMATION",
            "intent": intent,
            "entities": entities,
            "missing": [],
        }
        await self.save_session(business_id, phone, session_data)

        # Build confirmation text
        amount = entities.get("amount", 0)
        contact = entities.get("contact_name", "")
        product = entities.get("product_name", "")
        mode = entities.get("payment_mode", "credit")
        qty = entities.get("quantity", "")

        intent_labels = {
            "RECORD_SALE": "💰 Sale",
            "RECORD_PURCHASE": "🛒 Purchase",
            "RECORD_PAYMENT_IN": "💵 Payment In",
            "RECORD_PAYMENT_OUT": "💸 Payment Out",
            "RECORD_EXPENSE": "📝 Expense",
            "ADD_PRODUCT": "📦 Add Product",
            "UPDATE_STOCK": "📦 Stock Update",
            "SEND_REMINDER": "📩 Reminder",
            "CREATE_INVOICE": "🧾 Invoice",
        }
        label = intent_labels.get(intent, intent)

        parts = [f"{label}"]
        if contact:
            parts.append(f"👤 {contact}")
        if amount:
            parts.append(f"💲 {format_amount(int(float(amount) * 100))}")
        if product:
            parts.append(f"📦 {product}")
        if qty:
            parts.append(f"📏 {qty} {entities.get('unit', '')}")
        if mode and intent in ("RECORD_SALE", "RECORD_PURCHASE", "RECORD_PAYMENT_IN", "RECORD_PAYMENT_OUT"):
            parts.append(f"💳 {mode}")

        confirm_text = "\n".join(parts) + "\n\nSahi hai?"

        return [OutgoingMessage(
            to=phone,
            text=confirm_text,
            message_type="buttons",
            buttons=[{"id": "confirm", "title": "✅ Sahi hai"}, {"id": "cancel", "title": "❌ Cancel"}],
        )]

    async def _execute_action(
        self, intent: str, entities: dict, business: Business, db: AsyncSession,
    ) -> list[OutgoingMessage]:
        """Execute the confirmed action."""
        phone = business.phone_number
        amount = float(entities.get("amount", 0))
        contact_name = entities.get("contact_name", "")
        product_name = entities.get("product_name", "")
        mode = entities.get("payment_mode", "credit")
        qty = entities.get("quantity")
        unit = entities.get("unit")
        desc = entities.get("description")

        try:
            if intent == "RECORD_SALE":
                result = await record_sale(
                    business.id, contact_name, amount, mode, desc, product_name,
                    float(qty) if qty else None, unit, db=db,
                )
                bal = format_amount(result.new_balance)
                msg = f"✅ Sale recorded: {format_amount(result.transaction.amount)} — {contact_name}\nBalance: {bal}"
                msgs = [OutgoingMessage(to=phone, text=msg)]
                for alert in result.alerts:
                    msgs.append(OutgoingMessage(to=phone, text=alert))
                return msgs

            if intent == "RECORD_PURCHASE":
                result = await record_purchase(
                    business.id, contact_name, amount, mode, desc, product_name,
                    float(qty) if qty else None, unit, db=db,
                )
                bal = format_amount(result.new_balance)
                msg = f"✅ Purchase recorded: {format_amount(result.transaction.amount)} — {contact_name}\nBalance: {bal}"
                return [OutgoingMessage(to=phone, text=msg)]

            if intent == "RECORD_PAYMENT_IN":
                result = await record_payment_in(
                    business.id, contact_name, amount, mode, db=db,
                )
                bal = format_amount(result.new_balance)
                msg = f"✅ Payment received: {format_amount(result.transaction.amount)} from {contact_name}\nBalance: {bal}"
                return [OutgoingMessage(to=phone, text=msg)]

            if intent == "RECORD_PAYMENT_OUT":
                result = await record_payment_out(
                    business.id, contact_name, amount, mode, db=db,
                )
                bal = format_amount(result.new_balance)
                msg = f"✅ Payment sent: {format_amount(result.transaction.amount)} to {contact_name}\nBalance: {bal}"
                return [OutgoingMessage(to=phone, text=msg)]

            if intent == "RECORD_EXPENSE":
                result = await record_expense(business.id, amount, desc, db=db)
                msg = f"✅ Expense recorded: {format_amount(result.transaction.amount)}"
                if desc:
                    msg += f" — {desc}"
                return [OutgoingMessage(to=phone, text=msg)]

            if intent == "ADD_PRODUCT":
                product = await add_product(
                    business.id, product_name, amount, unit=unit or "piece", db=db,
                )
                return [OutgoingMessage(
                    to=phone,
                    text=f"✅ Product added: {product.name} — {format_amount(product.selling_price)}/{product.unit}",
                )]

            if intent == "UPDATE_STOCK":
                result = await update_stock(business.id, product_name, float(qty or 0), db)
                if result:
                    return [OutgoingMessage(
                        to=phone,
                        text=f"✅ Stock updated: {result.product.name} — {result.new_stock} {result.product.unit}",
                    )]
                return [OutgoingMessage(to=phone, text=f"❌ Product '{product_name}' nahi mila.")]

            if intent == "SEND_REMINDER":
                result = await send_payment_reminder(
                    business.id, contact_name, business.business_name, db
                )
                return [OutgoingMessage(to=phone, text=result.message)]

            if intent == "CREATE_INVOICE":
                match = await find_contact(business.id, contact_name, db)
                if not match.contact:
                    return [OutgoingMessage(to=phone, text=f"❌ '{contact_name}' nahi mila.")]
                from src.core.invoicing import create_invoice as _create_inv

                inv_result = await _create_inv(
                    business.id, match.contact.id,
                    [{"product_name": "Items", "quantity": 1, "unit_price_rupees": amount, "gst_rate": 0}],
                    db,
                )
                return [OutgoingMessage(
                    to=phone,
                    text=f"🧾 Invoice {inv_result.invoice.invoice_number} ready! Total: {format_amount(inv_result.invoice.total_amount)}",
                )]

            return [OutgoingMessage(to=phone, text="✅ Done!")]

        except Exception as e:
            logger.error("Action execution failed: %s", e, exc_info=True)
            return [OutgoingMessage(to=phone, text=f"❌ Error: {str(e)[:100]}")]

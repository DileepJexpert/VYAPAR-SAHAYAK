"""Auto-reply for customer messages."""

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Business


@dataclass
class OutgoingMessage:
    to: str
    text: str
    message_type: str = "text"  # text, buttons, list, template, document
    buttons: list[dict] | None = None
    sections: list[dict] | None = None
    document_url: str | None = None
    filename: str | None = None


async def handle_customer_message(
    business: Business, customer_phone: str, message_text: str, db: AsyncSession
) -> list[OutgoingMessage]:
    """Handle a message from a customer (not the owner)."""
    messages = []

    if not business.auto_reply_enabled:
        return messages

    # Auto-reply to customer
    if business.auto_reply_message:
        reply = business.auto_reply_message
    else:
        reply = (
            f"🙏 Namaste! {business.business_name} mein aapka swagat hai. "
            f"Abhi owner available nahi hain. Jaldi reply karenge. 🙏"
        )

    messages.append(OutgoingMessage(to=customer_phone, text=reply))

    # Notify owner
    notification = f"📩 Customer message from {customer_phone}: {message_text}"
    messages.append(OutgoingMessage(to=business.phone_number, text=notification))

    return messages

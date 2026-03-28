"""Central message dispatcher."""

import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.core.auto_reply import OutgoingMessage, handle_customer_message
from src.core.conversation import ConversationManager
from src.core.onboarding import handle_new_user
from src.models import Business, MessageLog
from src.whatsapp.parser import ParsedMessage

logger = logging.getLogger(__name__)


async def route_message(
    parsed_msg: ParsedMessage,
    db: AsyncSession,
    redis_client=None,
) -> list[OutgoingMessage]:
    """Main entry point for processing an incoming WhatsApp message."""

    # Look up business by recipient phone (our number) first, then by sender
    result = await db.execute(
        select(Business).where(Business.phone_number == parsed_msg.to_phone)
    )
    business = result.scalar_one_or_none()

    # If no business found by to_phone, check if sender is a business owner
    if not business:
        result = await db.execute(
            select(Business).where(Business.phone_number == parsed_msg.from_phone)
        )
        business = result.scalar_one_or_none()

    # New user — start onboarding
    if not business:
        conv_mgr = ConversationManager(redis_client, db)
        session = await conv_mgr.get_session("new", parsed_msg.from_phone)
        messages, new_state = await handle_new_user(
            parsed_msg.from_phone, parsed_msg.text or "", session, db
        )
        if new_state.get("state") != "IDLE":
            await conv_mgr.save_session("new", parsed_msg.from_phone, new_state)
        else:
            await conv_mgr.clear_session("new", parsed_msg.from_phone)
        return messages

    # Update last active
    business.last_active_at = datetime.now(timezone.utc)

    # Determine sender role
    is_owner = parsed_msg.from_phone == business.phone_number

    if not is_owner:
        # Customer message → auto-reply
        return await handle_customer_message(
            business, parsed_msg.from_phone, parsed_msg.text or "", db
        )

    # Owner message — check message limit
    if business.subscription_plan == "free":
        if business.messages_used_today >= settings.FREE_TIER_DAILY_MESSAGE_LIMIT:
            return [OutgoingMessage(
                to=business.phone_number,
                text=f"⚠️ Aaj ka free limit ({settings.FREE_TIER_DAILY_MESSAGE_LIMIT} messages) khatam ho gaya. Kal dobara try karein ya upgrade karein.",
            )]
    business.messages_used_today += 1

    # Process with conversation manager
    conv_mgr = ConversationManager(redis_client, db)
    session = await conv_mgr.get_session(str(business.id), business.phone_number)

    messages = await conv_mgr.handle_message(
        session,
        parsed_msg.text or "",
        parsed_msg.button_reply_id,
        business,
        db,
    )

    # Log the message
    log = MessageLog(
        business_id=business.id,
        whatsapp_message_id=parsed_msg.message_id,
        direction="in",
        from_phone=parsed_msg.from_phone,
        to_phone=parsed_msg.to_phone,
        message_type=parsed_msg.message_type,
        content=parsed_msg.text,
    )
    db.add(log)

    return messages

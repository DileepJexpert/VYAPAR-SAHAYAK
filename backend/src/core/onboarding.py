"""New user onboarding flow."""

import logging
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auto_reply import OutgoingMessage
from src.models import Business

logger = logging.getLogger(__name__)


async def handle_new_user(
    phone_number: str, message_text: str, session_state: dict | None, db: AsyncSession
) -> tuple[list[OutgoingMessage], dict]:
    """Handle onboarding for a new user.

    Returns (messages_to_send, updated_session_state).
    """
    state = (session_state or {}).get("state", "ONBOARDING_START")

    if state == "ONBOARDING_START":
        welcome = (
            "🙏 Namaste! Vyapar Sahayak mein aapka swagat hai.\n"
            "Main aapka AI munshi hoon — dukaan ka hisaab-kitaab, "
            "payment reminders, aur daily summary sambhal sakta hoon.\n\n"
            "Shuru karein? Aapki dukaan ka naam batayein:"
        )
        return (
            [OutgoingMessage(to=phone_number, text=welcome)],
            {"state": "ONBOARDING_NAME", "phone": phone_number},
        )

    if state == "ONBOARDING_NAME":
        business_name = message_text.strip()
        if len(business_name) < 2:
            return (
                [OutgoingMessage(to=phone_number, text="Dukaan ka naam batayein (kam se kam 2 akshar):")],
                session_state,
            )
        return (
            [OutgoingMessage(
                to=phone_number,
                text=f"✅ \"{business_name}\" — badhiya!\n\nAap kis language mein baat karna chahenge?",
                message_type="buttons",
                buttons=[
                    {"id": "lang_hindi", "title": "Hindi"},
                    {"id": "lang_english", "title": "English"},
                    {"id": "lang_hinglish", "title": "Hinglish"},
                ],
            )],
            {**session_state, "state": "ONBOARDING_LANGUAGE", "business_name": business_name},
        )

    if state == "ONBOARDING_LANGUAGE":
        # Determine language from button reply or text
        text_lower = message_text.lower().strip()
        lang_map = {
            "lang_hindi": "hindi", "lang_english": "english", "lang_hinglish": "hinglish",
            "hindi": "hindi", "english": "english", "hinglish": "hinglish",
        }
        language = lang_map.get(text_lower, "hinglish")
        business_name = session_state.get("business_name", "My Business")

        # Create business in DB
        business = Business(
            phone_number=phone_number,
            business_name=business_name,
            language=language,
            onboarded_at=datetime.now(timezone.utc),
            last_active_at=datetime.now(timezone.utc),
        )
        db.add(business)
        await db.flush()

        success_msg = (
            f"✅ {business_name} ready hai!\n\n"
            "Try karein — voice note ya text bhejein:\n"
            "🎤 'Sharma ji ko 5000 ka maal diya udhar'\n\n"
            "Ya type karein:\n"
            "📝 'help' — sab features dekhein"
        )
        return (
            [OutgoingMessage(to=phone_number, text=success_msg)],
            {"state": "IDLE"},
        )

    # Fallback
    return (
        [OutgoingMessage(to=phone_number, text="Type 'help' for assistance.")],
        {"state": "IDLE"},
    )

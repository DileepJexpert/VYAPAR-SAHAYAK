"""Payment reminder functionality."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.contacts import find_contact
from src.core.reports import format_amount
from src.models import Contact


@dataclass
class ReminderResult:
    success: bool
    message: str
    contact_name: str


@dataclass
class BulkReminderResult:
    count_sent: int
    count_no_phone: int
    contacts_reminded: list[str]


def format_reminder_message(business_name: str, contact_name: str, amount_rupees: float) -> str:
    amount_str = format_amount(int(amount_rupees * 100))
    return (
        f"🙏 Namaste {contact_name}, {business_name} mein aapka "
        f"{amount_str} baaki hai. Kripya jaldi payment karein. 🙏"
    )


async def send_payment_reminder(
    business_id: UUID, contact_name: str, business_name: str, db: AsyncSession
) -> ReminderResult:
    """Send a payment reminder to a contact."""
    match = await find_contact(business_id, contact_name, db)
    if not match.contact:
        return ReminderResult(
            success=False, message=f"❌ '{contact_name}' nahi mila.", contact_name=contact_name
        )

    contact = match.contact
    if contact.running_balance <= 0:
        return ReminderResult(
            success=False,
            message=f"✅ {contact.name} ka koi udhar nahi hai.",
            contact_name=contact.name,
        )

    if not contact.phone_number:
        return ReminderResult(
            success=False,
            message=f"📱 {contact.name} ka phone number nahi hai. Pehle add karein.",
            contact_name=contact.name,
        )

    # Send via WhatsApp
    from src.whatsapp.client import get_whatsapp_client

    wa = get_whatsapp_client()
    msg = format_reminder_message(business_name, contact.name, contact.running_balance / 100)
    result = await wa.send_text(contact.phone_number, msg)

    if result.success:
        return ReminderResult(
            success=True,
            message=f"✅ {contact.name} ko reminder bhej diya ({format_amount(contact.running_balance)}).",
            contact_name=contact.name,
        )
    return ReminderResult(
        success=False,
        message=f"❌ Reminder bhejne mein error: {result.error}",
        contact_name=contact.name,
    )


async def send_bulk_reminders(
    business_id: UUID,
    business_name: str,
    min_amount_rupees: float = 500,
    db: AsyncSession = None,
) -> BulkReminderResult:
    """Send reminders to all contacts with outstanding balance > min_amount."""
    min_paisa = int(min_amount_rupees * 100)
    result = await db.execute(
        select(Contact).where(
            Contact.business_id == business_id,
            Contact.running_balance > min_paisa,
        ).order_by(Contact.running_balance.desc())
    )
    contacts = list(result.scalars().all())

    from src.whatsapp.client import get_whatsapp_client

    wa = get_whatsapp_client()
    sent = 0
    no_phone = 0
    reminded = []

    for contact in contacts:
        if not contact.phone_number:
            no_phone += 1
            continue

        msg = format_reminder_message(business_name, contact.name, contact.running_balance / 100)
        send_result = await wa.send_text(contact.phone_number, msg)
        if send_result.success:
            sent += 1
            reminded.append(contact.name)

    return BulkReminderResult(count_sent=sent, count_no_phone=no_phone, contacts_reminded=reminded)

"""OTP generation and verification for shop owner login."""

import random
import string
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.exceptions import BusinessNotFoundError, OTPError
from src.models import Business, OTPCode


async def generate_otp(phone_number: str, db: AsyncSession) -> str:
    """Generate a 6-digit OTP for the given phone number.

    Verifies the phone belongs to a registered business.
    Stores OTP in DB with expiry.
    Returns the OTP code (in production, send via WhatsApp instead of returning).
    """
    # Check business exists
    result = await db.execute(
        select(Business).where(Business.phone_number == phone_number)
    )
    business = result.scalar_one_or_none()
    if not business:
        raise BusinessNotFoundError(f"No business registered for {phone_number}")

    # Generate random 6-digit code
    code = "".join(random.choices(string.digits, k=settings.OTP_LENGTH))
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=settings.OTP_EXPIRY_SECONDS)

    otp = OTPCode(
        phone_number=phone_number,
        code=code,
        purpose="login",
        expires_at=expires_at,
    )
    db.add(otp)
    await db.flush()

    return code


async def verify_otp(phone_number: str, code: str, db: AsyncSession) -> Business:
    """Verify OTP and return the associated business.

    Raises OTPError if invalid or expired.
    """
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(OTPCode).where(
            OTPCode.phone_number == phone_number,
            OTPCode.code == code,
            OTPCode.is_used == False,  # noqa: E712
            OTPCode.expires_at > now,
        ).order_by(OTPCode.created_at.desc())
    )
    otp = result.scalar_one_or_none()

    if not otp:
        raise OTPError("Invalid or expired OTP")

    # Mark as used
    otp.is_used = True
    await db.flush()

    # Get associated business
    result = await db.execute(
        select(Business).where(Business.phone_number == phone_number)
    )
    business = result.scalar_one_or_none()
    if not business:
        raise BusinessNotFoundError(f"No business found for {phone_number}")

    return business

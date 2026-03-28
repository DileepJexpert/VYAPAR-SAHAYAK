"""JWT token creation and verification."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from src.config import settings


def create_access_token(subject: str, token_type: str, extra_claims: dict | None = None) -> str:
    """Create a JWT access token."""
    expires = datetime.now(timezone.utc) + timedelta(
        minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": subject,
        "type": token_type,
        "exp": expires,
        "iat": datetime.now(timezone.utc),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(subject: str, token_type: str) -> str:
    """Create a JWT refresh token."""
    expires = datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": subject,
        "type": token_type,
        "exp": expires,
        "iat": datetime.now(timezone.utc),
        "refresh": True,
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def verify_token(token: str) -> dict:
    """Verify and decode a JWT token. Raises jwt.InvalidTokenError on failure."""
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


def create_admin_tokens(admin_id: UUID, role: str) -> dict:
    """Create access + refresh tokens for an admin user."""
    subject = str(admin_id)
    access = create_access_token(subject, "admin", {"role": role})
    refresh = create_refresh_token(subject, "admin")
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}


def create_owner_tokens(business_id: UUID, phone: str) -> dict:
    """Create access + refresh tokens for a shop owner."""
    subject = str(business_id)
    access = create_access_token(subject, "owner", {"phone": phone})
    refresh = create_refresh_token(subject, "owner")
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}

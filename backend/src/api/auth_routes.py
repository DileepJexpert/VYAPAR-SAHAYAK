"""Authentication routes: admin login, owner OTP, token refresh."""

from datetime import datetime, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from passlib.hash import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import (
    AdminLoginRequest,
    AdminUserResponse,
    BusinessBrief,
    MessageResponse,
    OwnerOTPRequest,
    OwnerOTPVerify,
    RefreshTokenRequest,
    TokenResponse,
)
from src.auth.jwt_handler import (
    create_admin_tokens,
    create_owner_tokens,
    verify_token,
)
from src.auth.otp import generate_otp, verify_otp
from src.database import get_db
from src.exceptions import BusinessNotFoundError, OTPError
from src.models import AdminUser

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/admin/login", response_model=TokenResponse)
async def admin_login(body: AdminLoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AdminUser).where(AdminUser.username == body.username)
    )
    admin = result.scalar_one_or_none()

    if not admin or not bcrypt.verify(body.password, admin.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if not admin.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account disabled")

    admin.last_login_at = datetime.now(timezone.utc)
    await db.flush()

    tokens = create_admin_tokens(admin.id, admin.role)
    return TokenResponse(
        **tokens,
        user=AdminUserResponse(
            id=admin.id, username=admin.username, name=admin.name, role=admin.role
        ),
    )


@router.post("/owner/request-otp", response_model=MessageResponse)
async def request_otp(body: OwnerOTPRequest, db: AsyncSession = Depends(get_db)):
    try:
        code = await generate_otp(body.phone_number, db)
        # In production: send OTP via WhatsApp. For dev, log it.
        # TODO: Integrate WhatsApp sending once client is ready
        return MessageResponse(message="OTP sent", expires_in=300)
    except BusinessNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found for this phone number",
        )


@router.post("/owner/verify-otp", response_model=TokenResponse)
async def verify_otp_route(body: OwnerOTPVerify, db: AsyncSession = Depends(get_db)):
    try:
        business = await verify_otp(body.phone_number, body.otp, db)
    except (OTPError, BusinessNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired OTP"
        )

    tokens = create_owner_tokens(business.id, business.phone_number)
    return TokenResponse(
        **tokens,
        business=BusinessBrief(
            id=business.id, name=business.business_name, phone=business.phone_number
        ),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(body: RefreshTokenRequest):
    try:
        payload = verify_token(body.refresh_token)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )

    if not payload.get("refresh"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not a refresh token"
        )

    token_type = payload.get("type", "owner")
    from src.auth.jwt_handler import create_access_token

    extra = {}
    if token_type == "admin":
        extra["role"] = payload.get("role", "admin")
    elif token_type == "owner":
        extra["phone"] = payload.get("phone", "")

    new_access = create_access_token(payload["sub"], token_type, extra)
    return TokenResponse(
        access_token=new_access, refresh_token=body.refresh_token, token_type="bearer"
    )

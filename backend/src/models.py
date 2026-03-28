"""All SQLAlchemy models — 9 tables."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from src.database import Base


def utcnow():
    return datetime.now(timezone.utc)


def new_uuid():
    return uuid.uuid4()


# ─── BUSINESSES ─────────────────────────────────────────────


class Business(Base):
    __tablename__ = "businesses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    phone_number: Mapped[str] = mapped_column(String(15), unique=True, nullable=False, index=True)
    business_name: Mapped[str] = mapped_column(String(200), nullable=False)
    owner_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    gstin: Mapped[str | None] = mapped_column(String(20), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    language: Mapped[str] = mapped_column(String(10), default="hinglish")
    subscription_plan: Mapped[str] = mapped_column(String(20), default="free")
    messages_used_today: Mapped[int] = mapped_column(Integer, default=0)
    daily_summary_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    daily_summary_time: Mapped[str] = mapped_column(String(5), default="21:00")
    auto_reply_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    auto_reply_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    onboarded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_active_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    contacts: Mapped[list["Contact"]] = relationship(back_populates="business", lazy="selectin")
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="business", lazy="selectin"
    )
    products: Mapped[list["Product"]] = relationship(back_populates="business", lazy="selectin")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="business", lazy="selectin")


# ─── CONTACTS ───────────────────────────────────────────────


class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    name_normalized: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    phone_number: Mapped[str | None] = mapped_column(String(15), nullable=True)
    contact_type: Mapped[str] = mapped_column(String(20), default="customer")  # customer, supplier
    running_balance: Mapped[int] = mapped_column(BigInteger, default=0)  # paisa
    last_transaction_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    business: Mapped["Business"] = relationship(back_populates="contacts")
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="contact", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_contacts_business_name", "business_id", "name_normalized"),
    )


# ─── TRANSACTIONS ───────────────────────────────────────────


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    contact_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contacts.id"), nullable=True, index=True
    )
    type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # SALE, PURCHASE, PAYMENT_IN, PAYMENT_OUT, EXPENSE
    amount: Mapped[int] = mapped_column(BigInteger, nullable=False)  # paisa
    payment_mode: Mapped[str] = mapped_column(String(20), default="credit")  # cash, upi, credit
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    product_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    quantity: Mapped[float | None] = mapped_column(Float, nullable=True)
    unit: Mapped[str | None] = mapped_column(String(20), nullable=True)
    source_message_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    original_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    transaction_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    business: Mapped["Business"] = relationship(back_populates="transactions")
    contact: Mapped["Contact | None"] = relationship(back_populates="transactions")

    __table_args__ = (
        Index("ix_transactions_business_date", "business_id", "transaction_date"),
    )


# ─── PRODUCTS ───────────────────────────────────────────────


class Product(Base):
    __tablename__ = "products"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    name_normalized: Mapped[str] = mapped_column(String(200), nullable=False)
    selling_price: Mapped[int] = mapped_column(BigInteger, default=0)  # paisa
    purchase_price: Mapped[int | None] = mapped_column(BigInteger, nullable=True)  # paisa
    unit: Mapped[str] = mapped_column(String(20), default="piece")
    current_stock: Mapped[float] = mapped_column(Float, default=0)
    low_stock_threshold: Mapped[float | None] = mapped_column(Float, nullable=True)
    hsn_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    gst_rate: Mapped[float] = mapped_column(Float, default=0)  # percentage: 5, 12, 18, 28
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    business: Mapped["Business"] = relationship(back_populates="products")

    __table_args__ = (
        Index("ix_products_business_name", "business_id", "name_normalized"),
    )


# ─── MESSAGE LOGS ───────────────────────────────────────────


class MessageLog(Base):
    __tablename__ = "message_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    business_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=True, index=True
    )
    whatsapp_message_id: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    direction: Mapped[str] = mapped_column(String(5), nullable=False)  # in, out
    from_phone: Mapped[str] = mapped_column(String(15), nullable=False)
    to_phone: Mapped[str] = mapped_column(String(15), nullable=False)
    message_type: Mapped[str] = mapped_column(String(20), nullable=False)  # text, audio, etc.
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcription: Mapped[str | None] = mapped_column(Text, nullable=True)
    intent: Mapped[str | None] = mapped_column(String(30), nullable=True)
    entities: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    llm_provider: Mapped[str | None] = mapped_column(String(20), nullable=True)
    llm_latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transcription_latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        Index("ix_message_logs_business_created", "business_id", "created_at"),
    )


# ─── CONVERSATION SESSIONS ─────────────────────────────────


class ConversationSession(Base):
    __tablename__ = "conversation_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    phone_number: Mapped[str] = mapped_column(String(15), nullable=False)
    state: Mapped[str] = mapped_column(String(30), nullable=False)  # IDLE, AWAITING_*, ONBOARDING_*
    context: Mapped[dict] = mapped_column(JSON, default=dict)
    intent: Mapped[str | None] = mapped_column(String(30), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        Index("ix_conv_sessions_business_phone", "business_id", "phone_number"),
    )


# ─── ADMIN USERS ────────────────────────────────────────────


class AdminUser(Base):
    __tablename__ = "admin_users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="admin")  # admin, super_admin
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


# ─── OTP CODES ──────────────────────────────────────────────


class OTPCode(Base):
    __tablename__ = "otp_codes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    phone_number: Mapped[str] = mapped_column(String(15), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(6), nullable=False)
    purpose: Mapped[str] = mapped_column(String(20), default="login")
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


# ─── INVOICES ───────────────────────────────────────────────


class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=new_uuid)
    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    contact_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contacts.id"), nullable=True
    )
    invoice_number: Mapped[str] = mapped_column(String(30), nullable=False)
    subtotal: Mapped[int] = mapped_column(BigInteger, nullable=False)  # paisa
    cgst_amount: Mapped[int] = mapped_column(BigInteger, default=0)
    sgst_amount: Mapped[int] = mapped_column(BigInteger, default=0)
    igst_amount: Mapped[int] = mapped_column(BigInteger, default=0)
    total_amount: Mapped[int] = mapped_column(BigInteger, nullable=False)  # paisa
    items: Mapped[list] = mapped_column(JSON, nullable=False)
    pdf_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="generated")  # generated, sent, paid
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    business: Mapped["Business"] = relationship(back_populates="invoices")

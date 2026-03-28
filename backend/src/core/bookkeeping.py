"""Core bookkeeping engine. All amounts stored in paisa."""

import logging
from dataclasses import dataclass
from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.contacts import create_contact, find_contact
from src.models import Contact, Transaction

logger = logging.getLogger(__name__)


@dataclass
class TransactionResult:
    transaction: Transaction
    contact: Contact | None
    new_balance: int  # paisa
    alerts: list[str]


@dataclass
class BalanceResult:
    contact: Contact
    balance_rupees: float
    last_transactions: list[Transaction]


@dataclass
class DailySummary:
    date: str
    total_sales: int  # paisa
    total_purchases: int
    total_payments_in: int
    total_payments_out: int
    total_expenses: int
    net_position: int
    transaction_count: int
    top_credit_customers: list[dict]
    total_outstanding: int


@dataclass
class CreditReport:
    customers_who_owe: list[dict]
    total_receivable: int  # paisa
    suppliers_we_owe: list[dict]
    total_payable: int


async def record_sale(
    business_id: UUID,
    contact_name: str,
    amount_rupees: float,
    payment_mode: str = "credit",
    description: str | None = None,
    product_name: str | None = None,
    quantity: float | None = None,
    unit: str | None = None,
    source_message_id: str | None = None,
    original_text: str | None = None,
    db: AsyncSession = None,
) -> TransactionResult:
    """Record a sale. If credit, increase contact balance (they owe more)."""
    amount_paisa = int(amount_rupees * 100)
    contact = await _get_or_create_contact(business_id, contact_name, "customer", db)

    txn = Transaction(
        business_id=business_id,
        contact_id=contact.id,
        type="SALE",
        amount=amount_paisa,
        payment_mode=payment_mode,
        description=description,
        product_name=product_name,
        quantity=quantity,
        unit=unit,
        source_message_id=source_message_id,
        original_text=original_text,
    )
    db.add(txn)

    alerts = []
    if payment_mode == "credit":
        contact.running_balance += amount_paisa

    contact.last_transaction_at = datetime.now(timezone.utc)
    await db.flush()

    # Handle stock deduction
    if product_name and quantity:
        alerts.extend(await _deduct_stock(business_id, product_name, quantity, db))

    return TransactionResult(
        transaction=txn, contact=contact, new_balance=contact.running_balance, alerts=alerts
    )


async def record_purchase(
    business_id: UUID,
    contact_name: str,
    amount_rupees: float,
    payment_mode: str = "credit",
    description: str | None = None,
    product_name: str | None = None,
    quantity: float | None = None,
    unit: str | None = None,
    source_message_id: str | None = None,
    original_text: str | None = None,
    db: AsyncSession = None,
) -> TransactionResult:
    """Record a purchase. If credit, decrease contact balance (we owe more)."""
    amount_paisa = int(amount_rupees * 100)
    contact = await _get_or_create_contact(business_id, contact_name, "supplier", db)

    txn = Transaction(
        business_id=business_id,
        contact_id=contact.id,
        type="PURCHASE",
        amount=amount_paisa,
        payment_mode=payment_mode,
        description=description,
        product_name=product_name,
        quantity=quantity,
        unit=unit,
        source_message_id=source_message_id,
        original_text=original_text,
    )
    db.add(txn)

    if payment_mode == "credit":
        contact.running_balance -= amount_paisa

    contact.last_transaction_at = datetime.now(timezone.utc)
    await db.flush()

    # Handle stock addition
    alerts = []
    if product_name and quantity:
        await _add_stock(business_id, product_name, quantity, db)

    return TransactionResult(
        transaction=txn, contact=contact, new_balance=contact.running_balance, alerts=alerts
    )


async def record_payment_in(
    business_id: UUID,
    contact_name: str,
    amount_rupees: float,
    payment_mode: str = "cash",
    source_message_id: str | None = None,
    original_text: str | None = None,
    db: AsyncSession = None,
) -> TransactionResult:
    """Customer paid us. Decrease their balance (they owe less)."""
    amount_paisa = int(amount_rupees * 100)
    contact = await _get_or_create_contact(business_id, contact_name, "customer", db)

    txn = Transaction(
        business_id=business_id,
        contact_id=contact.id,
        type="PAYMENT_IN",
        amount=amount_paisa,
        payment_mode=payment_mode,
        source_message_id=source_message_id,
        original_text=original_text,
    )
    db.add(txn)
    contact.running_balance -= amount_paisa
    contact.last_transaction_at = datetime.now(timezone.utc)
    await db.flush()

    return TransactionResult(
        transaction=txn, contact=contact, new_balance=contact.running_balance, alerts=[]
    )


async def record_payment_out(
    business_id: UUID,
    contact_name: str,
    amount_rupees: float,
    payment_mode: str = "cash",
    source_message_id: str | None = None,
    original_text: str | None = None,
    db: AsyncSession = None,
) -> TransactionResult:
    """We paid supplier. Increase balance toward 0 (we owe less)."""
    amount_paisa = int(amount_rupees * 100)
    contact = await _get_or_create_contact(business_id, contact_name, "supplier", db)

    txn = Transaction(
        business_id=business_id,
        contact_id=contact.id,
        type="PAYMENT_OUT",
        amount=amount_paisa,
        payment_mode=payment_mode,
        source_message_id=source_message_id,
        original_text=original_text,
    )
    db.add(txn)
    contact.running_balance += amount_paisa
    contact.last_transaction_at = datetime.now(timezone.utc)
    await db.flush()

    return TransactionResult(
        transaction=txn, contact=contact, new_balance=contact.running_balance, alerts=[]
    )


async def record_expense(
    business_id: UUID,
    amount_rupees: float,
    description: str | None = None,
    source_message_id: str | None = None,
    original_text: str | None = None,
    db: AsyncSession = None,
) -> TransactionResult:
    """Business expense. No contact involved."""
    amount_paisa = int(amount_rupees * 100)

    txn = Transaction(
        business_id=business_id,
        type="EXPENSE",
        amount=amount_paisa,
        payment_mode="cash",
        description=description,
        source_message_id=source_message_id,
        original_text=original_text,
    )
    db.add(txn)
    await db.flush()

    return TransactionResult(transaction=txn, contact=None, new_balance=0, alerts=[])


async def get_contact_balance(
    business_id: UUID, contact_name: str, db: AsyncSession
) -> BalanceResult | None:
    """Return contact balance + last 5 transactions."""
    match = await find_contact(business_id, contact_name, db)
    if match.match_type == "none":
        return None
    contact = match.contact
    if not contact:
        return None

    result = await db.execute(
        select(Transaction)
        .where(Transaction.business_id == business_id, Transaction.contact_id == contact.id)
        .order_by(Transaction.created_at.desc())
        .limit(5)
    )
    txns = list(result.scalars().all())

    return BalanceResult(
        contact=contact,
        balance_rupees=contact.running_balance / 100,
        last_transactions=txns,
    )


async def get_daily_summary(
    business_id: UUID, target_date: date, db: AsyncSession
) -> DailySummary:
    """Aggregate all transactions for a given date."""
    start = datetime(target_date.year, target_date.month, target_date.day, tzinfo=timezone.utc)
    end = datetime(
        target_date.year, target_date.month, target_date.day, 23, 59, 59, tzinfo=timezone.utc
    )

    result = await db.execute(
        select(Transaction).where(
            Transaction.business_id == business_id,
            Transaction.transaction_date >= start,
            Transaction.transaction_date <= end,
        )
    )
    txns = list(result.scalars().all())

    sales = sum(t.amount for t in txns if t.type == "SALE")
    purchases = sum(t.amount for t in txns if t.type == "PURCHASE")
    payments_in = sum(t.amount for t in txns if t.type == "PAYMENT_IN")
    payments_out = sum(t.amount for t in txns if t.type == "PAYMENT_OUT")
    expenses = sum(t.amount for t in txns if t.type == "EXPENSE")

    # Top credit customers
    cust_result = await db.execute(
        select(Contact)
        .where(Contact.business_id == business_id, Contact.running_balance > 0)
        .order_by(Contact.running_balance.desc())
        .limit(5)
    )
    top_customers = [
        {"name": c.name, "balance": c.running_balance}
        for c in cust_result.scalars().all()
    ]

    # Total outstanding
    outstanding_result = await db.execute(
        select(func.coalesce(func.sum(Contact.running_balance), 0)).where(
            Contact.business_id == business_id, Contact.running_balance > 0
        )
    )
    total_outstanding = outstanding_result.scalar() or 0

    return DailySummary(
        date=target_date.isoformat(),
        total_sales=sales,
        total_purchases=purchases,
        total_payments_in=payments_in,
        total_payments_out=payments_out,
        total_expenses=expenses,
        net_position=sales + payments_in - purchases - payments_out - expenses,
        transaction_count=len(txns),
        top_credit_customers=top_customers,
        total_outstanding=total_outstanding,
    )


async def get_credit_report(business_id: UUID, db: AsyncSession) -> CreditReport:
    """All contacts with running_balance != 0."""
    result = await db.execute(
        select(Contact).where(
            Contact.business_id == business_id, Contact.running_balance != 0
        ).order_by(func.abs(Contact.running_balance).desc())
    )
    contacts = list(result.scalars().all())

    customers_who_owe = [
        {"contact_id": str(c.id), "name": c.name, "balance": c.running_balance, "phone": c.phone_number}
        for c in contacts if c.running_balance > 0
    ]
    suppliers_we_owe = [
        {"contact_id": str(c.id), "name": c.name, "balance": c.running_balance, "phone": c.phone_number}
        for c in contacts if c.running_balance < 0
    ]

    return CreditReport(
        customers_who_owe=customers_who_owe,
        total_receivable=sum(c.running_balance for c in contacts if c.running_balance > 0),
        suppliers_we_owe=suppliers_we_owe,
        total_payable=abs(sum(c.running_balance for c in contacts if c.running_balance < 0)),
    )


async def get_transaction_history(
    business_id: UUID, contact_name: str, limit: int, db: AsyncSession
) -> list[Transaction]:
    """Last N transactions with a specific contact."""
    match = await find_contact(business_id, contact_name, db)
    if not match.contact:
        return []
    result = await db.execute(
        select(Transaction)
        .where(Transaction.business_id == business_id, Transaction.contact_id == match.contact.id)
        .order_by(Transaction.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


# ─── HELPERS ────────────────────────────────────────────────


async def _get_or_create_contact(
    business_id: UUID, contact_name: str, contact_type: str, db: AsyncSession
) -> Contact:
    """Find or create a contact."""
    match = await find_contact(business_id, contact_name, db)
    if match.contact:
        return match.contact
    return await create_contact(business_id, contact_name, contact_type, db=db)


async def _deduct_stock(
    business_id: UUID, product_name: str, quantity: float, db: AsyncSession
) -> list[str]:
    """Deduct stock and return alerts."""
    from src.core.catalogue import find_product, update_stock

    product = await find_product(business_id, product_name, db)
    if product and not isinstance(product, list):
        result = await update_stock(business_id, product_name, -quantity, db)
        if result and result.is_low_stock:
            return [f"⚠️ Stock kam hai: {product.name} — {product.current_stock} {product.unit} bacha"]
    return []


async def _add_stock(
    business_id: UUID, product_name: str, quantity: float, db: AsyncSession
):
    """Add stock on purchase."""
    from src.core.catalogue import find_product, update_stock

    product = await find_product(business_id, product_name, db)
    if product and not isinstance(product, list):
        await update_stock(business_id, product_name, quantity, db)

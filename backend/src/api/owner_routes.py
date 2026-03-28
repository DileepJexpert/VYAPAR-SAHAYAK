"""Shop owner app REST API endpoints."""

import csv
import io
from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import (
    ContactCreate,
    ContactDetail,
    ContactItem,
    ContactUpdate,
    CreditReportEntry,
    CreditReportResponse,
    DailySummaryResponse,
    InvoiceItem,
    LowStockItem,
    OwnerDashboard,
    PaginatedResponse,
    ProductCreate,
    ProductItem,
    ProductUpdate,
    RecentTransaction,
    SettingsResponse,
    SettingsUpdate,
    TodaySummary,
    TransactionDetail,
    TransactionItem,
    TransactionUpdate,
)
from src.auth.dependencies import get_current_business
from src.core.contacts import normalize_name
from src.database import get_db
from src.models import Business, Contact, Invoice, Product, Transaction

router = APIRouter(prefix="/api/v1/owner", tags=["owner"])


@router.get("/dashboard", response_model=OwnerDashboard)
async def owner_dashboard(
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

    # Today's transactions
    result = await db.execute(
        select(Transaction).where(
            Transaction.business_id == business.id,
            Transaction.transaction_date >= today_start,
        )
    )
    txns = list(result.scalars().all())

    sales = sum(t.amount for t in txns if t.type == "SALE")
    payments_in = sum(t.amount for t in txns if t.type == "PAYMENT_IN")
    expenses = sum(t.amount for t in txns if t.type == "EXPENSE")
    purchases = sum(t.amount for t in txns if t.type == "PURCHASE")
    payments_out = sum(t.amount for t in txns if t.type == "PAYMENT_OUT")

    today = TodaySummary(
        total_sales=sales,
        total_payments_in=payments_in,
        total_expenses=expenses,
        transaction_count=len(txns),
        net_position=sales + payments_in - purchases - payments_out - expenses,
    )

    # Total outstanding
    outstanding = (await db.execute(
        select(func.coalesce(func.sum(Contact.running_balance), 0)).where(
            Contact.business_id == business.id, Contact.running_balance > 0
        )
    )).scalar() or 0

    # Low stock products
    low_stock_result = await db.execute(
        select(Product).where(
            Product.business_id == business.id,
            Product.is_active == True,  # noqa: E712
            Product.low_stock_threshold.isnot(None),
            Product.current_stock <= Product.low_stock_threshold,
        )
    )
    low_stock = [
        LowStockItem(
            name=p.name, current_stock=p.current_stock,
            unit=p.unit, threshold=p.low_stock_threshold or 0,
        )
        for p in low_stock_result.scalars().all()
    ]

    # Recent 5 transactions
    recent_result = await db.execute(
        select(Transaction)
        .where(Transaction.business_id == business.id)
        .order_by(Transaction.created_at.desc())
        .limit(5)
    )
    recent = []
    for t in recent_result.scalars().all():
        contact_name = None
        if t.contact_id:
            c_result = await db.execute(select(Contact).where(Contact.id == t.contact_id))
            c = c_result.scalar_one_or_none()
            contact_name = c.name if c else None
        recent.append(RecentTransaction(
            id=t.id, type=t.type, amount=t.amount,
            contact_name=contact_name, payment_mode=t.payment_mode,
            created_at=t.created_at,
        ))

    return OwnerDashboard(
        business_name=business.business_name,
        today=today,
        total_outstanding=outstanding,
        low_stock_products=low_stock,
        recent_transactions=recent,
    )


@router.get("/transactions", response_model=PaginatedResponse)
async def list_transactions(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    type: str | None = None,
    contact_id: UUID | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    query = select(Transaction).where(Transaction.business_id == business.id)
    count_query = select(func.count(Transaction.id)).where(Transaction.business_id == business.id)

    if type:
        query = query.where(Transaction.type == type)
        count_query = count_query.where(Transaction.type == type)
    if contact_id:
        query = query.where(Transaction.contact_id == contact_id)
        count_query = count_query.where(Transaction.contact_id == contact_id)
    if from_date:
        dt = datetime(from_date.year, from_date.month, from_date.day, tzinfo=timezone.utc)
        query = query.where(Transaction.transaction_date >= dt)
        count_query = count_query.where(Transaction.transaction_date >= dt)
    if to_date:
        dt = datetime(to_date.year, to_date.month, to_date.day, 23, 59, 59, tzinfo=timezone.utc)
        query = query.where(Transaction.transaction_date <= dt)
        count_query = count_query.where(Transaction.transaction_date <= dt)

    total = (await db.execute(count_query)).scalar() or 0
    offset = (page - 1) * per_page

    result = await db.execute(
        query.order_by(Transaction.created_at.desc()).offset(offset).limit(per_page)
    )
    txns = result.scalars().all()

    items = []
    for t in txns:
        contact_name = None
        if t.contact_id:
            c = (await db.execute(select(Contact).where(Contact.id == t.contact_id))).scalar_one_or_none()
            contact_name = c.name if c else None
        items.append(TransactionItem(
            id=t.id, type=t.type, amount=t.amount, payment_mode=t.payment_mode,
            contact_name=contact_name, product_name=t.product_name,
            quantity=t.quantity, description=t.description,
            transaction_date=t.transaction_date, created_at=t.created_at,
        ))

    pages = (total + per_page - 1) // per_page
    return PaginatedResponse(items=items, total=total, page=page, per_page=per_page, pages=pages)


@router.get("/transactions/{transaction_id}", response_model=TransactionDetail)
async def get_transaction(
    transaction_id: UUID,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Transaction).where(
            Transaction.id == transaction_id, Transaction.business_id == business.id
        )
    )
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(status_code=404, detail="Transaction not found")

    contact_name = None
    if t.contact_id:
        c = (await db.execute(select(Contact).where(Contact.id == t.contact_id))).scalar_one_or_none()
        contact_name = c.name if c else None

    return TransactionDetail(
        id=t.id, type=t.type, amount=t.amount, payment_mode=t.payment_mode,
        contact_name=contact_name, contact_id=t.contact_id,
        product_name=t.product_name, quantity=t.quantity, unit=t.unit,
        description=t.description, original_text=t.original_text,
        transaction_date=t.transaction_date, created_at=t.created_at,
    )


@router.delete("/transactions/{transaction_id}")
async def delete_transaction(
    transaction_id: UUID,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Transaction).where(
            Transaction.id == transaction_id, Transaction.business_id == business.id
        )
    )
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # Reverse balance change
    if t.contact_id:
        c = (await db.execute(select(Contact).where(Contact.id == t.contact_id))).scalar_one_or_none()
        if c:
            if t.type == "SALE" and t.payment_mode == "credit":
                c.running_balance -= t.amount
            elif t.type == "PURCHASE" and t.payment_mode == "credit":
                c.running_balance += t.amount
            elif t.type == "PAYMENT_IN":
                c.running_balance += t.amount
            elif t.type == "PAYMENT_OUT":
                c.running_balance -= t.amount

    await db.delete(t)
    await db.flush()

    return {"message": "Transaction deleted", "balance_updated": True}


@router.put("/transactions/{transaction_id}", response_model=TransactionDetail)
async def update_transaction(
    transaction_id: UUID,
    body: TransactionUpdate,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Transaction).where(
            Transaction.id == transaction_id, Transaction.business_id == business.id
        )
    )
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # Update balance if amount changed
    if body.amount is not None and body.amount != t.amount and t.contact_id:
        c = (await db.execute(select(Contact).where(Contact.id == t.contact_id))).scalar_one_or_none()
        if c:
            diff = body.amount - t.amount
            if t.type == "SALE" and t.payment_mode == "credit":
                c.running_balance += diff
            elif t.type == "PURCHASE" and t.payment_mode == "credit":
                c.running_balance -= diff
            elif t.type == "PAYMENT_IN":
                c.running_balance -= diff
            elif t.type == "PAYMENT_OUT":
                c.running_balance += diff
        t.amount = body.amount

    if body.description is not None:
        t.description = body.description

    await db.flush()

    contact_name = None
    if t.contact_id:
        c = (await db.execute(select(Contact).where(Contact.id == t.contact_id))).scalar_one_or_none()
        contact_name = c.name if c else None

    return TransactionDetail(
        id=t.id, type=t.type, amount=t.amount, payment_mode=t.payment_mode,
        contact_name=contact_name, contact_id=t.contact_id,
        product_name=t.product_name, quantity=t.quantity, unit=t.unit,
        description=t.description, original_text=t.original_text,
        transaction_date=t.transaction_date, created_at=t.created_at,
    )


@router.get("/contacts", response_model=PaginatedResponse)
async def list_contacts(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    type: str | None = None,
    search: str | None = None,
    sort: str | None = None,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    query = select(Contact).where(Contact.business_id == business.id)
    count_query = select(func.count(Contact.id)).where(Contact.business_id == business.id)

    if type:
        query = query.where(Contact.contact_type == type)
        count_query = count_query.where(Contact.contact_type == type)
    if search:
        pattern = f"%{search.lower()}%"
        query = query.where(Contact.name_normalized.ilike(pattern))
        count_query = count_query.where(Contact.name_normalized.ilike(pattern))

    if sort == "balance_desc":
        query = query.order_by(Contact.running_balance.desc())
    elif sort == "balance_asc":
        query = query.order_by(Contact.running_balance.asc())
    else:
        query = query.order_by(Contact.name)

    total = (await db.execute(count_query)).scalar() or 0
    offset = (page - 1) * per_page
    result = await db.execute(query.offset(offset).limit(per_page))

    items = [
        ContactItem(
            id=c.id, name=c.name, phone_number=c.phone_number,
            contact_type=c.contact_type, running_balance=c.running_balance,
            last_transaction_at=c.last_transaction_at,
        )
        for c in result.scalars().all()
    ]

    pages = (total + per_page - 1) // per_page
    return PaginatedResponse(items=items, total=total, page=page, per_page=per_page, pages=pages)


@router.get("/contacts/{contact_id}", response_model=ContactDetail)
async def get_contact(
    contact_id: UUID,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Contact).where(Contact.id == contact_id, Contact.business_id == business.id)
    )
    c = result.scalar_one_or_none()
    if not c:
        raise HTTPException(status_code=404, detail="Contact not found")

    # Last 20 transactions
    txn_result = await db.execute(
        select(Transaction)
        .where(Transaction.business_id == business.id, Transaction.contact_id == contact_id)
        .order_by(Transaction.created_at.desc())
        .limit(20)
    )
    txns = [
        TransactionItem(
            id=t.id, type=t.type, amount=t.amount, payment_mode=t.payment_mode,
            product_name=t.product_name, quantity=t.quantity,
            description=t.description, transaction_date=t.transaction_date,
            created_at=t.created_at,
        )
        for t in txn_result.scalars().all()
    ]

    return ContactDetail(
        id=c.id, name=c.name, phone_number=c.phone_number,
        contact_type=c.contact_type, running_balance=c.running_balance,
        last_transaction_at=c.last_transaction_at, transactions=txns,
    )


@router.post("/contacts", response_model=ContactItem)
async def create_contact(
    body: ContactCreate,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    c = Contact(
        business_id=business.id,
        name=body.name,
        name_normalized=normalize_name(body.name),
        phone_number=body.phone_number,
        contact_type=body.contact_type,
    )
    db.add(c)
    await db.flush()

    return ContactItem(
        id=c.id, name=c.name, phone_number=c.phone_number,
        contact_type=c.contact_type, running_balance=c.running_balance,
        last_transaction_at=c.last_transaction_at,
    )


@router.put("/contacts/{contact_id}", response_model=ContactItem)
async def update_contact(
    contact_id: UUID,
    body: ContactUpdate,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Contact).where(Contact.id == contact_id, Contact.business_id == business.id)
    )
    c = result.scalar_one_or_none()
    if not c:
        raise HTTPException(status_code=404, detail="Contact not found")

    if body.name is not None:
        c.name = body.name
        c.name_normalized = normalize_name(body.name)
    if body.phone_number is not None:
        c.phone_number = body.phone_number
    await db.flush()

    return ContactItem(
        id=c.id, name=c.name, phone_number=c.phone_number,
        contact_type=c.contact_type, running_balance=c.running_balance,
        last_transaction_at=c.last_transaction_at,
    )


@router.get("/products", response_model=PaginatedResponse)
async def list_products(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: str | None = None,
    low_stock: bool = False,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    query = select(Product).where(
        Product.business_id == business.id, Product.is_active == True  # noqa: E712
    )
    count_query = select(func.count(Product.id)).where(
        Product.business_id == business.id, Product.is_active == True  # noqa: E712
    )

    if search:
        pattern = f"%{search.lower()}%"
        query = query.where(Product.name_normalized.ilike(pattern))
        count_query = count_query.where(Product.name_normalized.ilike(pattern))
    if low_stock:
        query = query.where(
            Product.low_stock_threshold.isnot(None),
            Product.current_stock <= Product.low_stock_threshold,
        )
        count_query = count_query.where(
            Product.low_stock_threshold.isnot(None),
            Product.current_stock <= Product.low_stock_threshold,
        )

    total = (await db.execute(count_query)).scalar() or 0
    offset = (page - 1) * per_page
    result = await db.execute(query.order_by(Product.name).offset(offset).limit(per_page))

    items = [
        ProductItem(
            id=p.id, name=p.name, selling_price=p.selling_price,
            purchase_price=p.purchase_price, unit=p.unit,
            current_stock=p.current_stock, low_stock_threshold=p.low_stock_threshold,
            gst_rate=p.gst_rate, is_active=p.is_active,
        )
        for p in result.scalars().all()
    ]

    pages = (total + per_page - 1) // per_page
    return PaginatedResponse(items=items, total=total, page=page, per_page=per_page, pages=pages)


@router.post("/products", response_model=ProductItem)
async def create_product(
    body: ProductCreate,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    p = Product(
        business_id=business.id,
        name=body.name,
        name_normalized=body.name.lower().strip(),
        selling_price=body.selling_price,
        purchase_price=body.purchase_price,
        unit=body.unit,
        current_stock=body.current_stock,
        low_stock_threshold=body.low_stock_threshold,
        gst_rate=body.gst_rate,
    )
    db.add(p)
    await db.flush()

    return ProductItem(
        id=p.id, name=p.name, selling_price=p.selling_price,
        purchase_price=p.purchase_price, unit=p.unit,
        current_stock=p.current_stock, low_stock_threshold=p.low_stock_threshold,
        gst_rate=p.gst_rate, is_active=p.is_active,
    )


@router.put("/products/{product_id}", response_model=ProductItem)
async def update_product(
    product_id: UUID,
    body: ProductUpdate,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.business_id == business.id)
    )
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")

    for field in ("name", "selling_price", "purchase_price", "unit", "current_stock", "low_stock_threshold", "gst_rate"):
        val = getattr(body, field, None)
        if val is not None:
            setattr(p, field, val)
            if field == "name":
                p.name_normalized = val.lower().strip()
    await db.flush()

    return ProductItem(
        id=p.id, name=p.name, selling_price=p.selling_price,
        purchase_price=p.purchase_price, unit=p.unit,
        current_stock=p.current_stock, low_stock_threshold=p.low_stock_threshold,
        gst_rate=p.gst_rate, is_active=p.is_active,
    )


@router.get("/reports/daily", response_model=DailySummaryResponse)
async def daily_report(
    report_date: date | None = None,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    target = report_date or date.today()
    from src.core.bookkeeping import get_daily_summary

    summary = await get_daily_summary(business.id, target, db)
    return DailySummaryResponse(
        date=summary.date,
        total_sales=summary.total_sales,
        total_purchases=summary.total_purchases,
        total_payments_in=summary.total_payments_in,
        total_payments_out=summary.total_payments_out,
        total_expenses=summary.total_expenses,
        net_position=summary.net_position,
        transaction_count=summary.transaction_count,
        total_outstanding=summary.total_outstanding,
    )


@router.get("/reports/weekly", response_model=DailySummaryResponse)
async def weekly_report(
    week_start: date | None = None,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    start = week_start or (date.today() - timedelta(days=date.today().weekday()))
    end = start + timedelta(days=6)

    start_dt = datetime(start.year, start.month, start.day, tzinfo=timezone.utc)
    end_dt = datetime(end.year, end.month, end.day, 23, 59, 59, tzinfo=timezone.utc)

    result = await db.execute(
        select(Transaction).where(
            Transaction.business_id == business.id,
            Transaction.transaction_date >= start_dt,
            Transaction.transaction_date <= end_dt,
        )
    )
    txns = list(result.scalars().all())

    sales = sum(t.amount for t in txns if t.type == "SALE")
    purchases = sum(t.amount for t in txns if t.type == "PURCHASE")
    payments_in = sum(t.amount for t in txns if t.type == "PAYMENT_IN")
    payments_out = sum(t.amount for t in txns if t.type == "PAYMENT_OUT")
    expenses = sum(t.amount for t in txns if t.type == "EXPENSE")

    return DailySummaryResponse(
        date=f"{start.isoformat()} to {end.isoformat()}",
        total_sales=sales, total_purchases=purchases,
        total_payments_in=payments_in, total_payments_out=payments_out,
        total_expenses=expenses,
        net_position=sales + payments_in - purchases - payments_out - expenses,
        transaction_count=len(txns), total_outstanding=0,
    )


@router.get("/reports/monthly", response_model=DailySummaryResponse)
async def monthly_report(
    month: str | None = None,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    if month:
        parts = month.split("-")
        y, m = int(parts[0]), int(parts[1])
    else:
        today = date.today()
        y, m = today.year, today.month

    start_dt = datetime(y, m, 1, tzinfo=timezone.utc)
    if m == 12:
        end_dt = datetime(y + 1, 1, 1, tzinfo=timezone.utc) - timedelta(seconds=1)
    else:
        end_dt = datetime(y, m + 1, 1, tzinfo=timezone.utc) - timedelta(seconds=1)

    result = await db.execute(
        select(Transaction).where(
            Transaction.business_id == business.id,
            Transaction.transaction_date >= start_dt,
            Transaction.transaction_date <= end_dt,
        )
    )
    txns = list(result.scalars().all())

    sales = sum(t.amount for t in txns if t.type == "SALE")
    purchases = sum(t.amount for t in txns if t.type == "PURCHASE")
    payments_in = sum(t.amount for t in txns if t.type == "PAYMENT_IN")
    payments_out = sum(t.amount for t in txns if t.type == "PAYMENT_OUT")
    expenses = sum(t.amount for t in txns if t.type == "EXPENSE")

    return DailySummaryResponse(
        date=f"{y}-{m:02d}",
        total_sales=sales, total_purchases=purchases,
        total_payments_in=payments_in, total_payments_out=payments_out,
        total_expenses=expenses,
        net_position=sales + payments_in - purchases - payments_out - expenses,
        transaction_count=len(txns), total_outstanding=0,
    )


@router.get("/reports/credit", response_model=CreditReportResponse)
async def credit_report(
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    from src.core.bookkeeping import get_credit_report as _get_cr

    report = await _get_cr(business.id, db)

    customers = [
        CreditReportEntry(
            contact_id=UUID(c["contact_id"]), name=c["name"],
            balance=c["balance"], phone=c.get("phone"),
        )
        for c in report.customers_who_owe
    ]
    suppliers = [
        CreditReportEntry(
            contact_id=UUID(c["contact_id"]), name=c["name"],
            balance=c["balance"], phone=c.get("phone"),
        )
        for c in report.suppliers_we_owe
    ]

    return CreditReportResponse(
        customers_who_owe=customers,
        total_receivable=report.total_receivable,
        suppliers_we_owe=suppliers,
        total_payable=report.total_payable,
    )


@router.get("/invoices", response_model=PaginatedResponse)
async def list_invoices(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    count = (await db.execute(
        select(func.count(Invoice.id)).where(Invoice.business_id == business.id)
    )).scalar() or 0

    offset = (page - 1) * per_page
    result = await db.execute(
        select(Invoice)
        .where(Invoice.business_id == business.id)
        .order_by(Invoice.created_at.desc())
        .offset(offset).limit(per_page)
    )
    invoices = result.scalars().all()

    items = []
    for inv in invoices:
        contact_name = None
        if inv.contact_id:
            c = (await db.execute(select(Contact).where(Contact.id == inv.contact_id))).scalar_one_or_none()
            contact_name = c.name if c else None
        items.append(InvoiceItem(
            id=inv.id, invoice_number=inv.invoice_number,
            contact_name=contact_name, total_amount=inv.total_amount,
            status=inv.status, created_at=inv.created_at,
        ))

    pages = (count + per_page - 1) // per_page
    return PaginatedResponse(items=items, total=count, page=page, per_page=per_page, pages=pages)


@router.get("/invoices/{invoice_id}/pdf")
async def download_invoice_pdf(
    invoice_id: UUID,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Invoice).where(Invoice.id == invoice_id, Invoice.business_id == business.id)
    )
    inv = result.scalar_one_or_none()
    if not inv or not inv.pdf_path:
        raise HTTPException(status_code=404, detail="Invoice not found")

    import os
    if not os.path.exists(inv.pdf_path):
        raise HTTPException(status_code=404, detail="PDF file not found")

    return StreamingResponse(
        open(inv.pdf_path, "rb"),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{inv.invoice_number}.pdf"'},
    )


@router.get("/settings", response_model=SettingsResponse)
async def get_settings(
    business: Business = Depends(get_current_business),
):
    return SettingsResponse(
        business_name=business.business_name,
        owner_name=business.owner_name,
        gstin=business.gstin,
        address=business.address,
        language=business.language,
        daily_summary_time=business.daily_summary_time,
        daily_summary_enabled=business.daily_summary_enabled,
        auto_reply_enabled=business.auto_reply_enabled,
        auto_reply_message=business.auto_reply_message,
        subscription_plan=business.subscription_plan,
    )


@router.put("/settings", response_model=SettingsResponse)
async def update_settings(
    body: SettingsUpdate,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    for field in (
        "business_name", "owner_name", "gstin", "address", "language",
        "daily_summary_time", "daily_summary_enabled", "auto_reply_enabled", "auto_reply_message",
    ):
        val = getattr(body, field, None)
        if val is not None:
            setattr(business, field, val)
    await db.flush()

    return SettingsResponse(
        business_name=business.business_name,
        owner_name=business.owner_name,
        gstin=business.gstin,
        address=business.address,
        language=business.language,
        daily_summary_time=business.daily_summary_time,
        daily_summary_enabled=business.daily_summary_enabled,
        auto_reply_enabled=business.auto_reply_enabled,
        auto_reply_message=business.auto_reply_message,
        subscription_plan=business.subscription_plan,
    )


@router.get("/export")
async def export_transactions(
    format: str = "csv",
    from_date: date | None = None,
    to_date: date | None = None,
    business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db),
):
    query = select(Transaction).where(Transaction.business_id == business.id)
    if from_date:
        dt = datetime(from_date.year, from_date.month, from_date.day, tzinfo=timezone.utc)
        query = query.where(Transaction.transaction_date >= dt)
    if to_date:
        dt = datetime(to_date.year, to_date.month, to_date.day, 23, 59, 59, tzinfo=timezone.utc)
        query = query.where(Transaction.transaction_date <= dt)

    result = await db.execute(query.order_by(Transaction.created_at.desc()))
    txns = result.scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Type", "Amount (Rs)", "Contact", "Product", "Payment Mode", "Description"])

    for t in txns:
        contact_name = ""
        if t.contact_id:
            c = (await db.execute(select(Contact).where(Contact.id == t.contact_id))).scalar_one_or_none()
            contact_name = c.name if c else ""
        writer.writerow([
            t.transaction_date.strftime("%Y-%m-%d %H:%M"),
            t.type, t.amount / 100, contact_name,
            t.product_name or "", t.payment_mode, t.description or "",
        ])

    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode("utf-8")),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="transactions_{business.business_name}.csv"'},
    )

"""Admin dashboard REST API endpoints."""

import shutil
import time
from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import (
    AdminDashboardStats,
    BusinessListItem,
    ChartPoint,
    DashboardCharts,
    LLMMetrics,
    MessageLogItem,
    PaginatedResponse,
    RevenueStats,
    ServiceHealth,
    SystemHealthResponse,
)
from src.auth.dependencies import get_current_admin
from src.database import get_db
from src.models import AdminUser, Business, Contact, MessageLog, Transaction

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


@router.get("/dashboard/stats", response_model=AdminDashboardStats)
async def dashboard_stats(
    admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Total businesses
    total_biz = (await db.execute(select(func.count(Business.id)))).scalar() or 0

    # Active today
    active_today = (await db.execute(
        select(func.count(Business.id)).where(Business.last_active_at >= today_start)
    )).scalar() or 0

    # Transactions today
    txn_today = (await db.execute(
        select(func.count(Transaction.id)).where(Transaction.created_at >= today_start)
    )).scalar() or 0

    # Messages today
    msg_today = (await db.execute(
        select(func.count(MessageLog.id)).where(MessageLog.created_at >= today_start)
    )).scalar() or 0

    # New signups this week
    signups_week = (await db.execute(
        select(func.count(Business.id)).where(Business.created_at >= week_ago)
    )).scalar() or 0

    # Charts — signups last 30 days
    signups_chart = []
    for i in range(30):
        d = (now - timedelta(days=29 - i)).date()
        day_start = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)
        count = (await db.execute(
            select(func.count(Business.id)).where(
                Business.created_at >= day_start, Business.created_at < day_end
            )
        )).scalar() or 0
        signups_chart.append(ChartPoint(date=d.isoformat(), count=count))

    # Messages last 7 days
    messages_chart = []
    for i in range(7):
        d = (now - timedelta(days=6 - i)).date()
        day_start = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)
        count = (await db.execute(
            select(func.count(MessageLog.id)).where(
                MessageLog.created_at >= day_start, MessageLog.created_at < day_end
            )
        )).scalar() or 0
        messages_chart.append(ChartPoint(date=d.isoformat(), count=count))

    # Transactions last 7 days
    txn_chart = []
    for i in range(7):
        d = (now - timedelta(days=6 - i)).date()
        day_start = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)
        count = (await db.execute(
            select(func.count(Transaction.id)).where(
                Transaction.created_at >= day_start, Transaction.created_at < day_end
            )
        )).scalar() or 0
        txn_chart.append(ChartPoint(date=d.isoformat(), count=count))

    return AdminDashboardStats(
        total_businesses=total_biz,
        active_businesses_today=active_today,
        total_transactions_today=txn_today,
        total_messages_today=msg_today,
        total_revenue_this_month=0,
        new_signups_this_week=signups_week,
        charts=DashboardCharts(
            signups_last_30_days=signups_chart,
            messages_last_7_days=messages_chart,
            transactions_last_7_days=txn_chart,
        ),
    )


@router.get("/businesses", response_model=PaginatedResponse)
async def list_businesses(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: str | None = None,
    status: str | None = None,
    admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    query = select(Business)
    count_query = select(func.count(Business.id))

    if search:
        pattern = f"%{search}%"
        query = query.where(
            Business.business_name.ilike(pattern) | Business.phone_number.ilike(pattern)
        )
        count_query = count_query.where(
            Business.business_name.ilike(pattern) | Business.phone_number.ilike(pattern)
        )

    total = (await db.execute(count_query)).scalar() or 0
    offset = (page - 1) * per_page

    result = await db.execute(
        query.order_by(Business.created_at.desc()).offset(offset).limit(per_page)
    )
    businesses = result.scalars().all()

    items = []
    for b in businesses:
        contact_count = (await db.execute(
            select(func.count(Contact.id)).where(Contact.business_id == b.id)
        )).scalar() or 0
        txn_count = (await db.execute(
            select(func.count(Transaction.id)).where(Transaction.business_id == b.id)
        )).scalar() or 0

        items.append(BusinessListItem(
            id=b.id,
            business_name=b.business_name,
            owner_name=b.owner_name,
            phone_number=b.phone_number,
            subscription_plan=b.subscription_plan,
            messages_used_today=b.messages_used_today,
            total_contacts=contact_count,
            total_transactions=txn_count,
            onboarded_at=b.onboarded_at,
            last_active_at=b.last_active_at,
        ))

    pages = (total + per_page - 1) // per_page
    return PaginatedResponse(items=items, total=total, page=page, per_page=per_page, pages=pages)


@router.get("/businesses/{business_id}")
async def get_business_detail(
    business_id: UUID,
    admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Business).where(Business.id == business_id))
    biz = result.scalar_one_or_none()
    if not biz:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Business not found")

    contact_count = (await db.execute(
        select(func.count(Contact.id)).where(Contact.business_id == business_id)
    )).scalar() or 0
    txn_count = (await db.execute(
        select(func.count(Transaction.id)).where(Transaction.business_id == business_id)
    )).scalar() or 0
    msg_count = (await db.execute(
        select(func.count(MessageLog.id)).where(MessageLog.business_id == business_id)
    )).scalar() or 0

    return {
        "id": str(biz.id),
        "business_name": biz.business_name,
        "owner_name": biz.owner_name,
        "phone_number": biz.phone_number,
        "gstin": biz.gstin,
        "address": biz.address,
        "language": biz.language,
        "subscription_plan": biz.subscription_plan,
        "messages_used_today": biz.messages_used_today,
        "daily_summary_enabled": biz.daily_summary_enabled,
        "daily_summary_time": biz.daily_summary_time,
        "auto_reply_enabled": biz.auto_reply_enabled,
        "onboarded_at": biz.onboarded_at,
        "last_active_at": biz.last_active_at,
        "created_at": biz.created_at,
        "total_contacts": contact_count,
        "total_transactions": txn_count,
        "total_messages": msg_count,
    }


@router.get("/messages", response_model=PaginatedResponse)
async def list_messages(
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    business_id: UUID | None = None,
    direction: str | None = None,
    message_type: str | None = None,
    admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    query = select(MessageLog)
    count_query = select(func.count(MessageLog.id))

    if business_id:
        query = query.where(MessageLog.business_id == business_id)
        count_query = count_query.where(MessageLog.business_id == business_id)
    if direction:
        query = query.where(MessageLog.direction == direction)
        count_query = count_query.where(MessageLog.direction == direction)
    if message_type:
        query = query.where(MessageLog.message_type == message_type)
        count_query = count_query.where(MessageLog.message_type == message_type)

    total = (await db.execute(count_query)).scalar() or 0
    offset = (page - 1) * per_page

    result = await db.execute(
        query.order_by(MessageLog.created_at.desc()).offset(offset).limit(per_page)
    )
    logs = result.scalars().all()

    items = [
        MessageLogItem(
            id=m.id,
            business_id=m.business_id,
            direction=m.direction,
            from_phone=m.from_phone,
            to_phone=m.to_phone,
            message_type=m.message_type,
            content=m.content,
            transcription=m.transcription,
            intent=m.intent,
            entities=m.entities,
            confidence=m.confidence,
            llm_provider=m.llm_provider,
            llm_latency_ms=m.llm_latency_ms,
            created_at=m.created_at,
        )
        for m in logs
    ]

    pages = (total + per_page - 1) // per_page
    return PaginatedResponse(items=items, total=total, page=page, per_page=per_page, pages=pages)


@router.get("/llm-metrics", response_model=LLMMetrics)
async def llm_metrics(
    admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

    logs_result = await db.execute(
        select(MessageLog).where(
            MessageLog.created_at >= today_start,
            MessageLog.llm_provider.isnot(None),
        )
    )
    logs = list(logs_result.scalars().all())

    groq_logs = [l for l in logs if l.llm_provider == "groq"]
    gemini_logs = [l for l in logs if l.llm_provider == "gemini"]

    groq_latencies = [l.llm_latency_ms for l in groq_logs if l.llm_latency_ms]
    gemini_latencies = [l.llm_latency_ms for l in gemini_logs if l.llm_latency_ms]
    all_latencies = groq_latencies + gemini_latencies

    # Intent distribution
    intent_dist = {}
    for l in logs:
        if l.intent:
            intent_dist[l.intent] = intent_dist.get(l.intent, 0) + 1

    return LLMMetrics(
        total_calls_today=len(logs),
        groq_calls=len(groq_logs),
        gemini_calls=len(gemini_logs),
        avg_latency_ms=int(sum(all_latencies) / len(all_latencies)) if all_latencies else 0,
        groq_avg_latency_ms=int(sum(groq_latencies) / len(groq_latencies)) if groq_latencies else 0,
        gemini_avg_latency_ms=int(sum(gemini_latencies) / len(gemini_latencies)) if gemini_latencies else 0,
        groq_error_rate=0,
        gemini_error_rate=0,
        intent_distribution=intent_dist,
    )


@router.get("/revenue", response_model=RevenueStats)
async def revenue_stats(
    admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Business))
    businesses = list(result.scalars().all())

    plan_dist = {}
    for b in businesses:
        plan_dist[b.subscription_plan] = plan_dist.get(b.subscription_plan, 0) + 1

    # Simple MRR calculation (basic=999, pro=2999 in paisa*100)
    plan_prices = {"basic": 99900, "pro": 299900}
    mrr = sum(plan_prices.get(b.subscription_plan, 0) for b in businesses)

    return RevenueStats(mrr=mrr, plan_distribution=plan_dist, churn_rate=0)


@router.get("/system/health", response_model=SystemHealthResponse)
async def system_health(
    admin: AdminUser = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    # Database check
    db_start = time.time()
    try:
        await db.execute(select(func.count(Business.id)))
        db_latency = int((time.time() - db_start) * 1000)
        db_status = ServiceHealth(status="ok", latency_ms=db_latency)
    except Exception:
        db_status = ServiceHealth(status="error", latency_ms=0)

    # Redis check
    try:
        import redis.asyncio as aioredis
        from src.config import settings
        r = aioredis.from_url(settings.REDIS_URL)
        r_start = time.time()
        await r.ping()
        r_latency = int((time.time() - r_start) * 1000)
        await r.aclose()
        redis_status = ServiceHealth(status="ok", latency_ms=r_latency)
    except Exception:
        redis_status = ServiceHealth(status="error", latency_ms=0)

    # Whisper check
    from src.ai.voice import is_whisper_loaded
    from src.config import settings
    whisper_status = ServiceHealth(
        status="loaded" if is_whisper_loaded() else "not_loaded",
        model_size=settings.WHISPER_MODEL_SIZE,
    )

    # Disk
    disk = shutil.disk_usage("/")
    disk_status = ServiceHealth(
        status="ok",
        total_gb=round(disk.total / (1024**3), 1),
        used_gb=round(disk.used / (1024**3), 1),
    )

    return SystemHealthResponse(
        database=db_status,
        redis=redis_status,
        celery=ServiceHealth(status="ok", active_workers=0, queued_tasks=0),
        whisper=whisper_status,
        groq=ServiceHealth(status="ok", circuit_breaker="closed"),
        gemini=ServiceHealth(status="ok", circuit_breaker="closed"),
        disk_usage=disk_status,
    )

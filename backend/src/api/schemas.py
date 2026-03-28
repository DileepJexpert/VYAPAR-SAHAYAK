"""All Pydantic request/response schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# ─── AUTH SCHEMAS ───────────────────────────────────────────


class AdminLoginRequest(BaseModel):
    username: str
    password: str


class OwnerOTPRequest(BaseModel):
    phone_number: str = Field(..., pattern=r"^\+91\d{10}$")


class OwnerOTPVerify(BaseModel):
    phone_number: str = Field(..., pattern=r"^\+91\d{10}$")
    otp: str = Field(..., min_length=6, max_length=6)


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class AdminUserResponse(BaseModel):
    id: UUID
    username: str
    name: str
    role: str


class BusinessBrief(BaseModel):
    id: UUID
    name: str
    phone: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: AdminUserResponse | None = None
    business: BusinessBrief | None = None


class MessageResponse(BaseModel):
    message: str
    expires_in: int | None = None


# ─── ADMIN DASHBOARD SCHEMAS ───────────────────────────────


class ChartPoint(BaseModel):
    date: str | None = None
    hour: int | None = None
    count: int | None = None
    amount: int | None = None
    avg_ms: int | None = None
    month: str | None = None


class DashboardCharts(BaseModel):
    signups_last_30_days: list[ChartPoint] = []
    messages_last_7_days: list[ChartPoint] = []
    transactions_last_7_days: list[ChartPoint] = []


class AdminDashboardStats(BaseModel):
    total_businesses: int
    active_businesses_today: int
    total_transactions_today: int
    total_messages_today: int
    total_revenue_this_month: int  # paisa
    new_signups_this_week: int
    charts: DashboardCharts


class BusinessListItem(BaseModel):
    id: UUID
    business_name: str
    owner_name: str | None
    phone_number: str
    subscription_plan: str
    messages_used_today: int
    total_contacts: int = 0
    total_transactions: int = 0
    onboarded_at: datetime | None
    last_active_at: datetime | None


class PaginatedResponse(BaseModel):
    items: list = []
    total: int
    page: int
    per_page: int
    pages: int


class MessageLogItem(BaseModel):
    id: UUID
    business_id: UUID | None
    business_name: str | None = None
    direction: str
    from_phone: str
    to_phone: str
    message_type: str
    content: str | None
    transcription: str | None
    intent: str | None
    entities: dict | None
    confidence: float | None
    llm_provider: str | None
    llm_latency_ms: int | None
    created_at: datetime


class LLMMetrics(BaseModel):
    total_calls_today: int
    groq_calls: int
    gemini_calls: int
    avg_latency_ms: int
    groq_avg_latency_ms: int
    gemini_avg_latency_ms: int
    groq_error_rate: float
    gemini_error_rate: float
    intent_distribution: dict[str, int] = {}
    latency_by_hour: list[ChartPoint] = []


class RevenueStats(BaseModel):
    mrr: int  # paisa
    plan_distribution: dict[str, int] = {}
    revenue_last_6_months: list[ChartPoint] = []
    churn_rate: float = 0


class ServiceHealth(BaseModel):
    status: str
    latency_ms: int | None = None
    active_workers: int | None = None
    queued_tasks: int | None = None
    model_size: str | None = None
    circuit_breaker: str | None = None
    total_gb: float | None = None
    used_gb: float | None = None


class SystemHealthResponse(BaseModel):
    database: ServiceHealth
    redis: ServiceHealth
    celery: ServiceHealth
    whisper: ServiceHealth
    groq: ServiceHealth
    gemini: ServiceHealth
    disk_usage: ServiceHealth


# ─── OWNER APP SCHEMAS ─────────────────────────────────────


class TodaySummary(BaseModel):
    total_sales: int = 0  # paisa
    total_payments_in: int = 0
    total_expenses: int = 0
    transaction_count: int = 0
    net_position: int = 0


class LowStockItem(BaseModel):
    name: str
    current_stock: float
    unit: str
    threshold: float


class RecentTransaction(BaseModel):
    id: UUID
    type: str
    amount: int  # paisa
    contact_name: str | None = None
    payment_mode: str
    created_at: datetime


class OwnerDashboard(BaseModel):
    business_name: str
    today: TodaySummary
    total_outstanding: int = 0  # paisa
    low_stock_products: list[LowStockItem] = []
    recent_transactions: list[RecentTransaction] = []


class TransactionItem(BaseModel):
    id: UUID
    type: str
    amount: int  # paisa
    payment_mode: str
    contact_name: str | None = None
    product_name: str | None = None
    quantity: float | None = None
    description: str | None = None
    transaction_date: datetime
    created_at: datetime


class TransactionDetail(TransactionItem):
    original_text: str | None = None
    contact_id: UUID | None = None
    unit: str | None = None


class TransactionUpdate(BaseModel):
    amount: int | None = None  # paisa
    description: str | None = None


class ContactItem(BaseModel):
    id: UUID
    name: str
    phone_number: str | None
    contact_type: str
    running_balance: int  # paisa
    last_transaction_at: datetime | None


class ContactCreate(BaseModel):
    name: str
    phone_number: str | None = None
    contact_type: str = "customer"


class ContactUpdate(BaseModel):
    name: str | None = None
    phone_number: str | None = None


class ContactDetail(ContactItem):
    transactions: list[TransactionItem] = []


class ProductItem(BaseModel):
    id: UUID
    name: str
    selling_price: int  # paisa
    purchase_price: int | None
    unit: str
    current_stock: float
    low_stock_threshold: float | None
    gst_rate: float
    is_active: bool


class ProductCreate(BaseModel):
    name: str
    selling_price: int  # paisa
    unit: str = "piece"
    current_stock: float = 0
    purchase_price: int | None = None
    low_stock_threshold: float | None = None
    gst_rate: float = 0


class ProductUpdate(BaseModel):
    name: str | None = None
    selling_price: int | None = None
    purchase_price: int | None = None
    unit: str | None = None
    current_stock: float | None = None
    low_stock_threshold: float | None = None
    gst_rate: float | None = None


class DailySummaryResponse(BaseModel):
    date: str
    total_sales: int = 0
    total_purchases: int = 0
    total_payments_in: int = 0
    total_payments_out: int = 0
    total_expenses: int = 0
    net_position: int = 0
    transaction_count: int = 0
    total_outstanding: int = 0


class CreditReportEntry(BaseModel):
    contact_id: UUID
    name: str
    balance: int  # paisa
    phone: str | None = None


class CreditReportResponse(BaseModel):
    customers_who_owe: list[CreditReportEntry] = []
    total_receivable: int = 0
    suppliers_we_owe: list[CreditReportEntry] = []
    total_payable: int = 0


class InvoiceItem(BaseModel):
    id: UUID
    invoice_number: str
    contact_name: str | None = None
    total_amount: int  # paisa
    status: str
    created_at: datetime


class SettingsResponse(BaseModel):
    business_name: str
    owner_name: str | None
    gstin: str | None
    address: str | None
    language: str
    daily_summary_time: str
    daily_summary_enabled: bool
    auto_reply_enabled: bool
    auto_reply_message: str | None
    subscription_plan: str


class SettingsUpdate(BaseModel):
    business_name: str | None = None
    owner_name: str | None = None
    gstin: str | None = None
    address: str | None = None
    language: str | None = None
    daily_summary_time: str | None = None
    daily_summary_enabled: bool | None = None
    auto_reply_enabled: bool | None = None
    auto_reply_message: str | None = None

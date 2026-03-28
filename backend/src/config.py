"""Application configuration using Pydantic Settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://vyapar:vyapar123@localhost:5432/vyapar_db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # WhatsApp BSP (AiSensy)
    WHATSAPP_API_KEY: str = ""
    WHATSAPP_API_BASE_URL: str = "https://backend.aisensy.com"
    WHATSAPP_VERIFY_TOKEN: str = "vyapar-webhook-verify-token"
    WHATSAPP_BUSINESS_NUMBER: str = "+918200012345"

    # LLM — Groq (primary)
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.1-70b-versatile"

    # LLM — Gemini (fallback)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"

    # LLM settings
    LLM_TIMEOUT_SECONDS: int = 10
    LLM_CIRCUIT_BREAKER_THRESHOLD: int = 3
    LLM_CIRCUIT_BREAKER_RECOVERY_SECONDS: int = 60

    # Whisper
    WHISPER_MODEL_SIZE: str = "small"
    WHISPER_DEVICE: str = "cpu"
    WHISPER_COMPUTE_TYPE: str = "int8"

    # Auth — JWT
    JWT_SECRET_KEY: str = "change-this-jwt-secret-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # Admin credentials
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD_HASH: str = ""

    # OTP
    OTP_EXPIRY_SECONDS: int = 300  # 5 minutes
    OTP_LENGTH: int = 6

    # CORS origins
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "https://admin.vyaparsahayak.com",
        "https://app.vyaparsahayak.com",
    ]

    # Frontend URLs
    ADMIN_DASHBOARD_URL: str = "http://localhost:5173"
    OWNER_APP_URL: str = "http://localhost:5174"

    # Razorpay (optional)
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""

    # Conversation
    CONVERSATION_TTL_SECONDS: int = 900  # 15 minutes

    # Free tier limits
    FREE_TIER_DAILY_MESSAGE_LIMIT: int = 50

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()

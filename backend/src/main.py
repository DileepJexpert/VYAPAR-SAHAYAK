"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup / shutdown."""
    logger.info("Starting Vyapar Sahayak backend...")
    # Pre-load Whisper model in background (optional on startup)
    try:
        from src.ai.voice import get_whisper_model

        get_whisper_model()
        logger.info("Whisper model loaded")
    except Exception as e:
        logger.warning("Whisper model not loaded: %s", e)

    yield
    logger.info("Shutting down Vyapar Sahayak backend...")


app = FastAPI(
    title="Vyapar Sahayak",
    description="AI WhatsApp Business Assistant for Indian SMEs",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
from src.api.health import router as health_router  # noqa: E402
from src.api.webhook import router as webhook_router  # noqa: E402
from src.api.auth_routes import router as auth_router  # noqa: E402

app.include_router(health_router)
app.include_router(webhook_router)
app.include_router(auth_router)

# Admin and Owner routes (imported after other modules are ready)
from src.api.admin_routes import router as admin_router  # noqa: E402
from src.api.owner_routes import router as owner_router  # noqa: E402

app.include_router(admin_router)
app.include_router(owner_router)

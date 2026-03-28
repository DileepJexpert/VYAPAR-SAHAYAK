"""All Celery tasks."""

import asyncio
import logging
from datetime import date, datetime, timezone

from src.workers.celery_app import app as celery_app

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Run async function from sync Celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=5)
def process_text_message(self, message_data: dict):
    """Process an incoming text, button_reply, or list_reply message."""
    async def _process():
        from src.database import async_session
        from src.whatsapp.client import get_whatsapp_client
        from src.whatsapp.parser import ParsedMessage

        parsed = ParsedMessage(
            message_id=message_data.get("message_id", ""),
            from_phone=message_data.get("from_phone", ""),
            to_phone=message_data.get("to_phone", ""),
            timestamp=message_data.get("timestamp", 0),
            message_type=message_data.get("message_type", "text"),
            text=message_data.get("text"),
            audio_url=None,
            button_reply_id=message_data.get("button_reply_id"),
            list_reply_id=message_data.get("list_reply_id"),
            raw_payload=message_data,
        )

        try:
            import redis.asyncio as aioredis
            from src.config import settings
            redis_client = aioredis.from_url(settings.REDIS_URL)
        except Exception:
            redis_client = None

        async with async_session() as db:
            from src.core.message_router import route_message
            messages = await route_message(parsed, db, redis_client)
            await db.commit()

        wa = get_whatsapp_client()
        for msg in messages:
            if msg.message_type == "buttons" and msg.buttons:
                await wa.send_buttons(msg.to, msg.text, msg.buttons)
            elif msg.message_type == "list" and msg.sections:
                await wa.send_list(msg.to, msg.text, "Select", msg.sections)
            elif msg.message_type == "document" and msg.document_url:
                await wa.send_document(msg.to, msg.document_url, msg.filename or "doc.pdf", msg.text)
            else:
                await wa.send_text(msg.to, msg.text)

        if redis_client:
            await redis_client.aclose()

    try:
        _run_async(_process())
    except Exception as e:
        logger.error("Error processing text message: %s", e, exc_info=True)
        raise self.retry(exc=e)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10)
def process_voice_message(self, message_data: dict):
    """Process an incoming voice note."""
    async def _process():
        from src.ai.voice import transcribe_voice_note
        from src.database import async_session
        from src.whatsapp.client import get_whatsapp_client
        from src.whatsapp.parser import ParsedMessage

        wa = get_whatsapp_client()
        from_phone = message_data.get("from_phone", "")

        # Send acknowledgment
        await wa.send_text(from_phone, "🎤 Aapki voice note sun raha hoon...")

        # Transcribe
        audio_url = message_data.get("audio_url", "")
        result = await transcribe_voice_note(audio_url)

        if not result.success:
            await wa.send_text(from_phone, "❌ Voice note samajh nahi aaya. Text mein bhejein.")
            return

        # Process transcribed text
        parsed = ParsedMessage(
            message_id=message_data.get("message_id", ""),
            from_phone=from_phone,
            to_phone=message_data.get("to_phone", ""),
            timestamp=message_data.get("timestamp", 0),
            message_type="text",
            text=result.text,
            audio_url=None,
            button_reply_id=None,
            list_reply_id=None,
            raw_payload=message_data,
        )

        try:
            import redis.asyncio as aioredis
            from src.config import settings
            redis_client = aioredis.from_url(settings.REDIS_URL)
        except Exception:
            redis_client = None

        async with async_session() as db:
            from src.core.message_router import route_message
            messages = await route_message(parsed, db, redis_client)

            # Log with transcription info
            from src.models import MessageLog
            log = MessageLog(
                whatsapp_message_id=message_data.get("message_id"),
                direction="in",
                from_phone=from_phone,
                to_phone=message_data.get("to_phone", ""),
                message_type="audio",
                content=audio_url,
                transcription=result.text,
                transcription_latency_ms=result.latency_ms,
            )
            db.add(log)
            await db.commit()

        for msg in messages:
            if msg.message_type == "buttons" and msg.buttons:
                await wa.send_buttons(msg.to, msg.text, msg.buttons)
            else:
                await wa.send_text(msg.to, msg.text)

        if redis_client:
            await redis_client.aclose()

    try:
        _run_async(_process())
    except Exception as e:
        logger.error("Error processing voice message: %s", e, exc_info=True)
        raise self.retry(exc=e)


@celery_app.task
def send_daily_summaries():
    """Check and send daily summaries to businesses at their configured time."""
    async def _send():
        from src.config import settings
        from src.core.bookkeeping import get_daily_summary
        from src.core.reports import format_daily_summary
        from src.database import async_session
        from src.models import Business
        from src.whatsapp.client import get_whatsapp_client
        from sqlalchemy import select

        now = datetime.now(timezone.utc)
        # IST = UTC + 5:30
        ist_hour = (now.hour + 5) % 24
        ist_minute = now.minute + 30
        if ist_minute >= 60:
            ist_hour = (ist_hour + 1) % 24
            ist_minute -= 60
        current_time = f"{ist_hour:02d}:{ist_minute // 5 * 5:02d}"

        async with async_session() as db:
            result = await db.execute(
                select(Business).where(
                    Business.daily_summary_enabled == True,  # noqa: E712
                    Business.daily_summary_time == current_time,
                )
            )
            businesses = list(result.scalars().all())

            wa = get_whatsapp_client()
            today = date.today()

            for biz in businesses:
                try:
                    summary = await get_daily_summary(biz.id, today, db)
                    text = await format_daily_summary(summary)
                    await wa.send_text(biz.phone_number, text)
                except Exception as e:
                    logger.error("Failed to send summary to %s: %s", biz.phone_number, e)

    _run_async(_send())


@celery_app.task
def reset_daily_message_counts():
    """Reset messages_used_today for all businesses at midnight."""
    async def _reset():
        from src.database import async_session
        from src.models import Business
        from sqlalchemy import update

        async with async_session() as db:
            await db.execute(update(Business).values(messages_used_today=0))
            await db.commit()

    _run_async(_reset())


@celery_app.task
def send_low_stock_alerts():
    """Send low stock alerts to business owners."""
    async def _alert():
        from src.core.catalogue import get_low_stock_products
        from src.database import async_session
        from src.models import Business
        from src.whatsapp.client import get_whatsapp_client
        from sqlalchemy import select

        async with async_session() as db:
            result = await db.execute(select(Business))
            businesses = list(result.scalars().all())
            wa = get_whatsapp_client()

            for biz in businesses:
                products = await get_low_stock_products(biz.id, db)
                if products:
                    lines = ["⚠️ Stock Kam Hai:"]
                    for p in products:
                        lines.append(f"  • {p.name}: {p.current_stock} {p.unit}")
                    await wa.send_text(biz.phone_number, "\n".join(lines))

    _run_async(_alert())

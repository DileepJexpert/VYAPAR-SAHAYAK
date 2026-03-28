"""WhatsApp and Razorpay webhook endpoints."""

import logging

from fastapi import APIRouter, Query, Request, Response

from src.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhook", tags=["webhooks"])


@router.get("/whatsapp")
async def verify_whatsapp_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    """WhatsApp webhook verification (GET)."""
    if hub_mode == "subscribe" and hub_verify_token == settings.WHATSAPP_VERIFY_TOKEN:
        return Response(content=hub_challenge, media_type="text/plain")
    return Response(status_code=403)


@router.post("/whatsapp")
async def receive_whatsapp_message(request: Request):
    """Receive incoming WhatsApp messages (POST).

    Parses the payload and dispatches to the task queue.
    """
    payload = await request.json()
    logger.info("Incoming WhatsApp webhook: %s", payload)

    try:
        from src.whatsapp.parser import parse_incoming_message

        parsed = parse_incoming_message(payload)

        if parsed.message_type == "audio":
            from src.workers.tasks import process_voice_message

            process_voice_message.delay(parsed.__dict__ | {"audio_url": parsed.audio_url})
        else:
            from src.workers.tasks import process_text_message

            process_text_message.delay({
                "message_id": parsed.message_id,
                "from_phone": parsed.from_phone,
                "to_phone": parsed.to_phone,
                "timestamp": parsed.timestamp,
                "message_type": parsed.message_type,
                "text": parsed.text,
                "button_reply_id": parsed.button_reply_id,
                "list_reply_id": parsed.list_reply_id,
            })
    except Exception as e:
        logger.error("Error processing webhook: %s", e, exc_info=True)

    # Always return 200 to WhatsApp
    return {"status": "ok"}


@router.post("/razorpay")
async def razorpay_webhook(request: Request):
    """Handle Razorpay payment webhooks."""
    payload = await request.json()
    logger.info("Razorpay webhook: %s", payload)
    # TODO: Verify signature and process payment events
    return {"status": "ok"}

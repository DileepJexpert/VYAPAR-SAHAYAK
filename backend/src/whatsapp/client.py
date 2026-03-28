"""WhatsApp message sending via AiSensy API."""

import asyncio
import logging
from dataclasses import dataclass

import httpx

from src.config import settings

logger = logging.getLogger(__name__)


@dataclass
class SendResult:
    success: bool
    message_id: str | None = None
    error: str | None = None


class WhatsAppClient:
    def __init__(self, api_key: str | None = None, base_url: str | None = None):
        self.api_key = api_key or settings.WHATSAPP_API_KEY
        self.base_url = base_url or settings.WHATSAPP_API_BASE_URL
        self.http = httpx.AsyncClient(timeout=30)

    async def send_text(self, to: str, text: str) -> SendResult:
        """Send a plain text message."""
        payload = {
            "apiKey": self.api_key,
            "campaignName": "text_reply",
            "destination": to.lstrip("+"),
            "userName": "Vyapar Sahayak",
            "message": text,
        }
        return await self._send_request(payload)

    async def send_buttons(
        self, to: str, body_text: str, buttons: list[dict]
    ) -> SendResult:
        """Send interactive button message. Max 3 buttons."""
        payload = {
            "apiKey": self.api_key,
            "campaignName": "button_reply",
            "destination": to.lstrip("+"),
            "userName": "Vyapar Sahayak",
            "templateParams": [],
            "message": body_text,
            "buttons": [
                {"type": "reply", "reply": {"id": b["id"], "title": b["title"]}}
                for b in buttons[:3]
            ],
        }
        return await self._send_request(payload)

    async def send_list(
        self, to: str, body_text: str, button_text: str, sections: list[dict]
    ) -> SendResult:
        """Send a list picker message."""
        payload = {
            "apiKey": self.api_key,
            "campaignName": "list_reply",
            "destination": to.lstrip("+"),
            "userName": "Vyapar Sahayak",
            "message": body_text,
            "listMessage": {
                "buttonText": button_text,
                "sections": sections,
            },
        }
        return await self._send_request(payload)

    async def send_document(
        self, to: str, document_url: str, filename: str, caption: str
    ) -> SendResult:
        """Send a document (PDF)."""
        payload = {
            "apiKey": self.api_key,
            "campaignName": "document_send",
            "destination": to.lstrip("+"),
            "userName": "Vyapar Sahayak",
            "media": {"url": document_url, "filename": filename},
            "caption": caption,
        }
        return await self._send_request(payload)

    async def send_template(
        self, to: str, template_name: str, language: str, parameters: list[str]
    ) -> SendResult:
        """Send a pre-approved template message."""
        payload = {
            "apiKey": self.api_key,
            "campaignName": template_name,
            "destination": to.lstrip("+"),
            "userName": "Vyapar Sahayak",
            "templateParams": parameters,
            "source": "api",
        }
        return await self._send_request(payload)

    async def _send_request(self, payload: dict, retries: int = 3) -> SendResult:
        """Send HTTP request with retry logic."""
        url = f"{self.base_url}/campaign/smart/api"
        for attempt in range(retries):
            try:
                resp = await self.http.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    return SendResult(success=True, message_id=data.get("messageId"))
                if resp.status_code == 429 or resp.status_code >= 500:
                    wait = (2**attempt)
                    logger.warning("WhatsApp API %d, retrying in %ds", resp.status_code, wait)
                    await asyncio.sleep(wait)
                    continue
                return SendResult(success=False, error=f"HTTP {resp.status_code}: {resp.text}")
            except httpx.TimeoutException:
                if attempt < retries - 1:
                    await asyncio.sleep(2**attempt)
                    continue
                return SendResult(success=False, error="Timeout")
            except Exception as e:
                return SendResult(success=False, error=str(e))
        return SendResult(success=False, error="Max retries exceeded")


# Singleton instance
_client: WhatsAppClient | None = None


def get_whatsapp_client() -> WhatsAppClient:
    global _client
    if _client is None:
        _client = WhatsAppClient()
    return _client

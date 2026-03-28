"""LLM client with Groq → Gemini failover and circuit breaker."""

import json
import logging
import re
import time
from dataclasses import dataclass, field

import httpx

from src.ai.prompts import SYSTEM_PROMPT_CLASSIFY
from src.config import settings

logger = logging.getLogger(__name__)

INTENTS = [
    "RECORD_SALE", "RECORD_PURCHASE", "RECORD_PAYMENT_IN", "RECORD_PAYMENT_OUT",
    "RECORD_EXPENSE", "CHECK_BALANCE", "DAILY_SUMMARY", "TRANSACTION_HISTORY",
    "CREDIT_REPORT", "SEND_REMINDER", "SEND_BULK_REMINDER", "ADD_PRODUCT",
    "UPDATE_STOCK", "CHECK_STOCK", "CREATE_INVOICE", "SET_BUSINESS_INFO",
    "HELP", "UNKNOWN",
]

REQUIRED_ENTITIES = {
    "RECORD_SALE": ["contact_name", "amount"],
    "RECORD_PURCHASE": ["contact_name", "amount"],
    "RECORD_PAYMENT_IN": ["contact_name", "amount"],
    "RECORD_PAYMENT_OUT": ["contact_name", "amount"],
    "RECORD_EXPENSE": ["amount"],
    "CHECK_BALANCE": ["contact_name"],
    "SEND_REMINDER": ["contact_name"],
    "ADD_PRODUCT": ["product_name", "amount"],
    "UPDATE_STOCK": ["product_name", "quantity"],
    "CHECK_STOCK": ["product_name"],
    "CREATE_INVOICE": ["contact_name"],
}


@dataclass
class LLMResult:
    intent: str
    entities: dict
    confidence: float
    missing_fields: list[str]
    provider_used: str
    latency_ms: int
    raw_response: str


@dataclass
class CircuitBreaker:
    failure_threshold: int = 3
    recovery_timeout: int = 60
    failures: int = 0
    last_failure_time: float = 0
    state: str = "closed"  # closed, open, half_open

    @property
    def is_available(self) -> bool:
        if self.state == "closed":
            return True
        if self.state == "open":
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = "half_open"
                return True
            return False
        return True

    def record_success(self):
        self.failures = 0
        self.state = "closed"

    def record_failure(self):
        self.failures += 1
        self.last_failure_time = time.time()
        if self.failures >= self.failure_threshold:
            self.state = "open"


class LLMClient:
    def __init__(self):
        self.groq_breaker = CircuitBreaker(
            failure_threshold=settings.LLM_CIRCUIT_BREAKER_THRESHOLD,
            recovery_timeout=settings.LLM_CIRCUIT_BREAKER_RECOVERY_SECONDS,
        )
        self.gemini_breaker = CircuitBreaker(
            failure_threshold=settings.LLM_CIRCUIT_BREAKER_THRESHOLD,
            recovery_timeout=settings.LLM_CIRCUIT_BREAKER_RECOVERY_SECONDS,
        )
        self.http = httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SECONDS)

    async def classify_and_extract(
        self, message_text: str, business_context: dict | None = None
    ) -> LLMResult:
        """Try Groq first, then Gemini. Parse JSON response."""
        user_message = message_text
        if business_context:
            context_str = json.dumps(business_context, ensure_ascii=False)
            user_message = f"[Business context: {context_str}]\n\nMessage: {message_text}"

        # Try Groq
        if self.groq_breaker.is_available and settings.GROQ_API_KEY:
            try:
                start = time.time()
                raw = await self._call_groq(SYSTEM_PROMPT_CLASSIFY, user_message)
                latency = int((time.time() - start) * 1000)
                self.groq_breaker.record_success()
                return self._parse_result(raw, "groq", latency)
            except Exception as e:
                logger.warning("Groq failed: %s", e)
                self.groq_breaker.record_failure()

        # Try Gemini
        if self.gemini_breaker.is_available and settings.GEMINI_API_KEY:
            try:
                start = time.time()
                raw = await self._call_gemini(SYSTEM_PROMPT_CLASSIFY, user_message)
                latency = int((time.time() - start) * 1000)
                self.gemini_breaker.record_success()
                return self._parse_result(raw, "gemini", latency)
            except Exception as e:
                logger.warning("Gemini failed: %s", e)
                self.gemini_breaker.record_failure()

        # Both failed — return UNKNOWN
        logger.error("All LLM providers failed")
        return LLMResult(
            intent="UNKNOWN", entities={}, confidence=0.0,
            missing_fields=[], provider_used="none", latency_ms=0, raw_response="",
        )

    async def _call_groq(self, system_prompt: str, user_message: str) -> str:
        resp = await self.http.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
            json={
                "model": settings.GROQ_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "temperature": 0.1,
                "max_tokens": 500,
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

    async def _call_gemini(self, system_prompt: str, user_message: str) -> str:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
        )
        resp = await self.http.post(
            url,
            json={
                "contents": [{"parts": [{"text": f"{system_prompt}\n\n{user_message}"}]}],
                "generationConfig": {"temperature": 0.1, "maxOutputTokens": 500},
            },
        )
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]

    def _parse_result(self, raw: str, provider: str, latency_ms: int) -> LLMResult:
        parsed = self._parse_json(raw)
        intent = parsed.get("intent", "UNKNOWN")
        if intent not in INTENTS:
            intent = "UNKNOWN"

        entities = parsed.get("entities", {})
        # Clean null values
        entities = {k: v for k, v in entities.items() if v is not None}

        confidence = float(parsed.get("confidence", 0.5))

        # Compute missing fields
        required = REQUIRED_ENTITIES.get(intent, [])
        missing = [f for f in required if f not in entities or entities[f] is None]

        return LLMResult(
            intent=intent,
            entities=entities,
            confidence=confidence,
            missing_fields=missing,
            provider_used=provider,
            latency_ms=latency_ms,
            raw_response=raw,
        )

    def _parse_json(self, raw: str) -> dict:
        """Extract JSON from LLM response, handling markdown wrapping."""
        raw = raw.strip()
        # Remove markdown code block
        match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw)
        if match:
            raw = match.group(1).strip()
        # Try direct parse
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
        # Try to find JSON object in text
        match = re.search(r"\{[\s\S]*\}", raw)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        logger.error("Failed to parse LLM JSON: %s", raw[:200])
        return {"intent": "UNKNOWN", "entities": {}, "confidence": 0.0, "missing_fields": []}


# Singleton
_llm_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client

"""Intent classification + entity extraction via LLM."""

from dataclasses import dataclass

from src.ai.llm_client import LLMResult, get_llm_client


@dataclass
class ClassificationResult:
    intent: str
    entities: dict
    confidence: float
    missing_fields: list[str]
    provider_used: str
    latency_ms: int


async def classify_and_extract(
    message_text: str, business_context: dict | None = None
) -> ClassificationResult:
    """Classify intent and extract entities from a message."""
    llm = get_llm_client()
    result: LLMResult = await llm.classify_and_extract(message_text, business_context)

    return ClassificationResult(
        intent=result.intent,
        entities=result.entities,
        confidence=result.confidence,
        missing_fields=result.missing_fields,
        provider_used=result.provider_used,
        latency_ms=result.latency_ms,
    )

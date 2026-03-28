"""Voice note transcription pipeline using faster-whisper."""

import logging
import os
import subprocess
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

import httpx

from src.config import settings

logger = logging.getLogger(__name__)


@dataclass
class TranscriptionResult:
    text: str
    language_detected: str
    duration_seconds: float
    latency_ms: int
    success: bool
    error: str | None = None


# Singleton model instance
_whisper_model = None


def get_whisper_model():
    """Lazy-load whisper model. Called once, reused forever."""
    global _whisper_model
    if _whisper_model is None:
        from faster_whisper import WhisperModel

        _whisper_model = WhisperModel(
            settings.WHISPER_MODEL_SIZE,
            device=settings.WHISPER_DEVICE,
            compute_type=settings.WHISPER_COMPUTE_TYPE,
        )
        logger.info("Whisper model loaded: %s", settings.WHISPER_MODEL_SIZE)
    return _whisper_model


def is_whisper_loaded() -> bool:
    return _whisper_model is not None


async def transcribe_voice_note(audio_url: str) -> TranscriptionResult:
    """Full pipeline: download → convert → transcribe → cleanup."""
    file_id = str(uuid.uuid4())
    ogg_path = Path(f"/tmp/{file_id}.ogg")
    wav_path = Path(f"/tmp/{file_id}.wav")
    start_time = time.time()

    try:
        # 1. Download OGG
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(audio_url)
            resp.raise_for_status()
            ogg_path.write_bytes(resp.content)

        # 2. Convert OGG → WAV (16kHz mono)
        result = subprocess.run(
            ["ffmpeg", "-i", str(ogg_path), "-ar", "16000", "-ac", "1", str(wav_path)],
            capture_output=True,
            timeout=30,
        )
        if result.returncode != 0:
            return TranscriptionResult(
                text="", language_detected="", duration_seconds=0,
                latency_ms=0, success=False, error=f"ffmpeg error: {result.stderr.decode()}"
            )

        # 3. Transcribe
        model = get_whisper_model()
        segments, info = model.transcribe(str(wav_path), language="hi", beam_size=5)
        text_parts = [segment.text for segment in segments]
        text = " ".join(text_parts).strip()

        latency = int((time.time() - start_time) * 1000)

        if not text:
            return TranscriptionResult(
                text="", language_detected=info.language,
                duration_seconds=info.duration, latency_ms=latency,
                success=False, error="Could not understand audio",
            )

        return TranscriptionResult(
            text=text,
            language_detected=info.language,
            duration_seconds=info.duration,
            latency_ms=latency,
            success=True,
        )
    except Exception as e:
        latency = int((time.time() - start_time) * 1000)
        logger.error("Transcription failed: %s", e, exc_info=True)
        return TranscriptionResult(
            text="", language_detected="", duration_seconds=0,
            latency_ms=latency, success=False, error=str(e),
        )
    finally:
        # 4. ALWAYS delete audio files (DPDP compliance)
        for p in (ogg_path, wav_path):
            try:
                if p.exists():
                    os.unlink(p)
            except OSError:
                pass

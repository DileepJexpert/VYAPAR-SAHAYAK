"""Pre-download Whisper model for Docker builds."""

from faster_whisper import WhisperModel

from src.config import settings


def download():
    print(f"Downloading Whisper model: {settings.WHISPER_MODEL_SIZE}")
    WhisperModel(settings.WHISPER_MODEL_SIZE, device="cpu", compute_type="int8")
    print("Model downloaded successfully.")


if __name__ == "__main__":
    download()

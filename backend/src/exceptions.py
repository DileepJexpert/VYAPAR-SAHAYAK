"""Custom exceptions for the application."""


class VyaparError(Exception):
    """Base exception for Vyapar Sahayak."""


class BusinessNotFoundError(VyaparError):
    """Raised when a business is not found."""


class ContactNotFoundError(VyaparError):
    """Raised when a contact is not found."""


class ProductNotFoundError(VyaparError):
    """Raised when a product is not found."""


class MessageLimitExceededError(VyaparError):
    """Raised when free tier message limit exceeded."""


class TranscriptionError(VyaparError):
    """Raised when voice transcription fails."""


class LLMError(VyaparError):
    """Raised when all LLM providers fail."""


class OTPError(VyaparError):
    """Raised on OTP generation/verification failure."""


class AuthenticationError(VyaparError):
    """Raised on authentication failure."""

"""Parse incoming WhatsApp webhook payloads into a common format."""

from dataclasses import dataclass


@dataclass
class ParsedMessage:
    message_id: str
    from_phone: str
    to_phone: str
    timestamp: int
    message_type: str  # text, audio, image, button_reply, list_reply
    text: str | None
    audio_url: str | None
    button_reply_id: str | None
    list_reply_id: str | None
    raw_payload: dict


def normalize_phone(phone: str) -> str:
    """Ensure phone has + prefix and Indian country code."""
    phone = phone.strip().replace(" ", "").replace("-", "")
    if phone.startswith("0"):
        phone = "+91" + phone[1:]
    elif phone.startswith("91") and len(phone) >= 12:
        phone = "+" + phone
    elif not phone.startswith("+"):
        phone = "+91" + phone
    return phone


def parse_incoming_message(payload: dict) -> ParsedMessage:
    """Normalize BSP payload into ParsedMessage.

    Handles AiSensy / WhatsApp Cloud API format.
    """
    # AiSensy direct format
    if "messageId" in payload:
        return _parse_aisensy_format(payload)

    # WhatsApp Cloud API format (via BSP wrapper)
    if "entry" in payload:
        return _parse_cloud_api_format(payload)

    # Fallback: try to extract what we can
    return _parse_aisensy_format(payload)


def _parse_aisensy_format(payload: dict) -> ParsedMessage:
    """Parse AiSensy-style webhook payload."""
    msg_type = payload.get("type", "text")
    text = None
    audio_url = None
    button_reply_id = None
    list_reply_id = None

    if msg_type == "text":
        text_obj = payload.get("text", {})
        text = text_obj.get("body", "") if isinstance(text_obj, dict) else str(text_obj)
    elif msg_type == "audio":
        audio = payload.get("audio", {})
        audio_url = audio.get("url", "")
    elif msg_type == "interactive":
        interactive = payload.get("interactive", {})
        itype = interactive.get("type", "")
        if itype == "button_reply":
            br = interactive.get("button_reply", {})
            button_reply_id = br.get("id", "")
            text = br.get("title", "")
            msg_type = "button_reply"
        elif itype == "list_reply":
            lr = interactive.get("list_reply", {})
            list_reply_id = lr.get("id", "")
            text = lr.get("title", "")
            msg_type = "list_reply"
    elif msg_type == "button":
        text = payload.get("button", {}).get("text", "")
        button_reply_id = payload.get("button", {}).get("payload", "")
        msg_type = "button_reply"

    return ParsedMessage(
        message_id=payload.get("messageId", payload.get("id", "")),
        from_phone=normalize_phone(str(payload.get("from", ""))),
        to_phone=normalize_phone(str(payload.get("to", ""))),
        timestamp=int(payload.get("timestamp", 0)),
        message_type=msg_type,
        text=text,
        audio_url=audio_url,
        button_reply_id=button_reply_id,
        list_reply_id=list_reply_id,
        raw_payload=payload,
    )


def _parse_cloud_api_format(payload: dict) -> ParsedMessage:
    """Parse WhatsApp Cloud API format (entry/changes/value/messages)."""
    try:
        entry = payload["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]
        message = value["messages"][0]
        metadata = value.get("metadata", {})
    except (KeyError, IndexError):
        return ParsedMessage(
            message_id="", from_phone="", to_phone="",
            timestamp=0, message_type="text", text="",
            audio_url=None, button_reply_id=None,
            list_reply_id=None, raw_payload=payload,
        )

    msg_type = message.get("type", "text")
    text = None
    audio_url = None
    button_reply_id = None
    list_reply_id = None

    if msg_type == "text":
        text = message.get("text", {}).get("body", "")
    elif msg_type == "audio":
        audio_url = message.get("audio", {}).get("url", "")
    elif msg_type == "interactive":
        interactive = message.get("interactive", {})
        itype = interactive.get("type", "")
        if itype == "button_reply":
            br = interactive.get("button_reply", {})
            button_reply_id = br.get("id")
            text = br.get("title")
            msg_type = "button_reply"
        elif itype == "list_reply":
            lr = interactive.get("list_reply", {})
            list_reply_id = lr.get("id")
            text = lr.get("title")
            msg_type = "list_reply"

    return ParsedMessage(
        message_id=message.get("id", ""),
        from_phone=normalize_phone(message.get("from", "")),
        to_phone=normalize_phone(metadata.get("display_phone_number", "")),
        timestamp=int(message.get("timestamp", 0)),
        message_type=msg_type,
        text=text,
        audio_url=audio_url,
        button_reply_id=button_reply_id,
        list_reply_id=list_reply_id,
        raw_payload=payload,
    )

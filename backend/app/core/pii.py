import re
from typing import Any

from app.core.logger import get_logger

logger = get_logger(__name__)

PATTERNS: list[tuple[str, str, str]] = [
    ("email", r"[\w.+-]+@[\w-]+\.[\w.]+", "[REDACTED_EMAIL]"),
    ("phone", r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", "[REDACTED_PHONE]"),
    ("ssn", r"\b\d{3}-\d{2}-\d{4}\b", "[REDACTED_SSN]"),
    ("cc", r"\b(?:\d[ -]*?){13,16}\b", "[REDACTED_CARD]"),
    ("ip", r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "[REDACTED_IP]"),
    ("aadhaar", r"\b[2-9]\d{3}\s?\d{4}\s?\d{4}\b", "[REDACTED_AADHAAR]"),
    ("pan", r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", "[REDACTED_PAN]"),
    ("passport", r"\b[A-Z]\d{7}\b", "[REDACTED_PASSPORT]"),
    ("name_prefix", r"(?:my name is|i am|i'm|called|name is)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)", "[REDACTED_NAME]"),
]

ADDRESS_PATTERNS = [
    re.compile(r"\b\d{1,5}\s+[A-Za-z0-9\s,.]+(?:street|st|road|rd|avenue|ave|lane|ln|colony|nagar|sector|phase|layout|apartment|apt|building|block)\b", re.IGNORECASE),
    re.compile(r"\b(?:flat|room|unit|door|house|plot)\s+no[:\s]*\d+\b", re.IGNORECASE),
]

_compiled: dict[str, re.Pattern] = {
    name: re.compile(pattern) for name, pattern, _ in PATTERNS
}


def redact(text: str, replacements: dict[str, str] | None = None) -> str:
    result = text
    for name, _, label in PATTERNS:
        if name == "name_prefix":
            result = _compiled[name].sub(label, result)
            continue
        result = _compiled[name].sub(label, result)
    for pattern in ADDRESS_PATTERNS:
        result = pattern.sub("[REDACTED_ADDRESS]", result)
    if replacements:
        for old, new in replacements.items():
            result = result.replace(old, new)
    return result


def redact_messages(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    logger.debug("Redacting PII from messages", count=len(messages))
    return [{**m, "content": redact(m.get("content", ""))} for m in messages]


def redact_response_data(data: Any) -> Any:
    """Recursively walk through a response structure and redact all string values."""
    if isinstance(data, str):
        return redact(data)
    if isinstance(data, dict):
        return {key: redact_response_data(value) for key, value in data.items()}
    if isinstance(data, list):
        return [redact_response_data(item) for item in data]
    return data

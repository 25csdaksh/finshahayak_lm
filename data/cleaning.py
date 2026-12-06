"""Conservative, reproducible text cleaning for EN/HI/GU financial corpora."""

import html
import re
import unicodedata
from typing import Optional, Tuple

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_MULTI_SPACE_RE = re.compile(r"[ \t]+")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")
_REPEATED_CHAR_RE = re.compile(r"(.)\1{14,}")  # 15+ identical consecutive chars

# Basic PII patterns (Indian financial context: PAN, Aadhaar-like 12-digit, email, phone)
_PAN_RE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
_AADHAAR_RE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def contains_pii(text: str) -> bool:
    """Detect common PII patterns (PAN, Aadhaar-like 12-digit, email)."""
    return bool(_PAN_RE.search(text) or _AADHAAR_RE.search(text) or _EMAIL_RE.search(text))


def clean_text(
    raw_text: str,
    min_chars: int = 20,
    max_chars: int = 50000,
) -> Tuple[str, Optional[str]]:
    """
    Conservatively clean raw text while preserving Gujarati/Hindi Unicode,
    financial numbers, and currency symbols (e.g., ₹, $).

    Returns (normalized_text, exclusion_reason_or_none).
    """
    if not isinstance(raw_text, str) or not raw_text.strip():
        return "", "empty_or_whitespace"

    # Detect replacement character indicating broken encoding
    if "\ufffd" in raw_text:
        return "", "corrupted_encoding"

    # Strip HTML tags and unescape entities
    text = html.unescape(_HTML_TAG_RE.sub(" ", raw_text))
    # NFC preserves Gujarati (U+0A80-0AFF) and Devanagari (U+0900-097F) without decomposing matras
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _MULTI_SPACE_RE.sub(" ", text)
    text = _MULTI_NEWLINE_RE.sub("\n\n", text).strip()

    if len(text) < min_chars:
        return text, "too_short"
    if len(text) > max_chars:
        return text, "too_long"
    if _REPEATED_CHAR_RE.search(text):
        return text, "excessive_repeated_chars"
    if contains_pii(text):
        return text, "pii_detected"

    return text, None

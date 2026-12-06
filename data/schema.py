"""Dataset record schema and validation for FinSahayakLM V2."""

import hashlib
from dataclasses import asdict, dataclass
from typing import Any, Dict, Optional

ALLOWED_LANGUAGES = {"en", "hi", "gu"}
ALLOWED_QUALITY_STATUS = {"approved", "excluded"}
ALLOWED_LICENSE_STATUS = {"approved", "unverified", "restricted"}
ALLOWED_SPLITS = {"train", "val", "test", "excluded"}


class RecordValidationError(ValueError):
    """Raised when a dataset record violates schema constraints."""


@dataclass
class DatasetRecord:
    record_id: str
    source_id: str
    source_document: str
    language: str
    domain: str
    content_type: str
    raw_text: str
    normalized_text: str = ""
    quality_status: str = "approved"
    license_status: str = "unverified"
    deduplication_hash: str = ""
    split: str = "excluded"
    exclusion_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def compute_dedup_hash(text: str) -> str:
    """Compute SHA-256 hex digest of normalized text for deduplication."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_record(rec: DatasetRecord) -> None:
    """Validate required fields and allowed enum values on a DatasetRecord."""
    for field_name in ("record_id", "source_id", "source_document", "domain", "content_type"):
        val = getattr(rec, field_name)
        if not isinstance(val, str) or not val.strip():
            raise RecordValidationError(f"Field '{field_name}' must be a non-empty string.")
    if rec.language not in ALLOWED_LANGUAGES:
        raise RecordValidationError(f"Unsupported language '{rec.language}'. Allowed: {ALLOWED_LANGUAGES}")
    if rec.quality_status not in ALLOWED_QUALITY_STATUS:
        raise RecordValidationError(f"Invalid quality_status: '{rec.quality_status}'")
    if rec.license_status not in ALLOWED_LICENSE_STATUS:
        raise RecordValidationError(f"Invalid license_status: '{rec.license_status}'")
    if rec.split not in ALLOWED_SPLITS:
        raise RecordValidationError(f"Invalid split: '{rec.split}'")
    if rec.quality_status == "excluded" and not rec.exclusion_reason:
        raise RecordValidationError("Excluded records must include a non-empty 'exclusion_reason'.")

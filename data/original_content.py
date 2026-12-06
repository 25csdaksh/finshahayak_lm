"""Original human-authored content intake, rights gate, and corpus integration."""

import hashlib
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from data.cleaning import clean_text, contains_pii
from data.pipeline import process_records
from data.schema import ALLOWED_LANGUAGES, DatasetRecord

APPROVAL_STATES = {
    "DRAFT",
    "SUBMITTED",
    "AUTHORSHIP_REVIEW",
    "RIGHTS_REVIEW",
    "FACT_CHECK",
    "LANGUAGE_REVIEW",
    "APPROVED_FOR_CORPUS",
    "REJECTED",
    "NEEDS_REVISION",
}

VALID_TRANSITIONS: Dict[str, set[str]] = {
    "DRAFT": {"SUBMITTED", "REJECTED"},
    "SUBMITTED": {"AUTHORSHIP_REVIEW", "REJECTED", "NEEDS_REVISION"},
    "AUTHORSHIP_REVIEW": {"RIGHTS_REVIEW", "REJECTED", "NEEDS_REVISION"},
    "RIGHTS_REVIEW": {"FACT_CHECK", "REJECTED", "NEEDS_REVISION"},
    "FACT_CHECK": {"LANGUAGE_REVIEW", "REJECTED", "NEEDS_REVISION"},
    "LANGUAGE_REVIEW": {"APPROVED_FOR_CORPUS", "REJECTED", "NEEDS_REVISION"},
    "NEEDS_REVISION": {"SUBMITTED", "REJECTED"},
    "APPROVED_FOR_CORPUS": set(),
    "REJECTED": set(),
}


class IntakeValidationError(ValueError):
    """Raised when an original content submission fails schema or rights checks."""


@dataclass
class OriginalContentSubmission:
    content_id: str
    title: str
    language: str
    domain: str
    content_type: str
    author_id: str
    authorship_declaration: bool
    rights_declaration: bool
    license_evidence_ref: str
    created_date: str
    review_date: Optional[str] = None
    reviewer_id: Optional[str] = None
    fact_check_status: str = "pending"
    source_citations: List[str] = field(default_factory=list)
    version: str = "1.0.0"
    quality_status: str = "pending"
    approval_status: str = "DRAFT"
    sha256_hash: str = ""
    exclusion_reason: Optional[str] = None
    body_text: str = ""

    def compute_content_hash(self) -> str:
        return hashlib.sha256(self.body_text.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def validate_submission_schema(sub: OriginalContentSubmission) -> None:
    """Validate required fields and types on an OriginalContentSubmission."""
    for fname in ("content_id", "title", "domain", "content_type", "author_id", "created_date", "version"):
        val = getattr(sub, fname)
        if not isinstance(val, str) or not val.strip():
            raise IntakeValidationError(f"Field '{fname}' must be a non-empty string.")
    if sub.language not in ALLOWED_LANGUAGES:
        raise IntakeValidationError(f"Unsupported language: '{sub.language}'")
    if sub.approval_status not in APPROVAL_STATES:
        raise IntakeValidationError(f"Invalid approval_status: '{sub.approval_status}'")
    if not sub.sha256_hash:
        sub.sha256_hash = sub.compute_content_hash()


def transition_approval_status(sub: OriginalContentSubmission, target_status: str) -> None:
    """Enforce explicit lifecycle transitions and rights/fact-check gates."""
    if target_status not in APPROVAL_STATES:
        raise IntakeValidationError(f"Unknown target status: '{target_status}'")
    allowed = VALID_TRANSITIONS.get(sub.approval_status, set())
    if target_status not in allowed:
        raise IntakeValidationError(
            f"Invalid lifecycle transition: {sub.approval_status} -> {target_status}"
        )
    if target_status == "APPROVED_FOR_CORPUS":
        if not sub.authorship_declaration:
            raise IntakeValidationError("Cannot approve without authorship_declaration=True.")
        if not sub.rights_declaration or not sub.license_evidence_ref.strip():
            raise IntakeValidationError("Cannot approve without rights_declaration and license_evidence_ref.")
        if sub.fact_check_status != "passed":
            raise IntakeValidationError("Cannot approve without fact_check_status='passed'.")
        if not sub.reviewer_id or not sub.review_date:
            raise IntakeValidationError("Cannot approve without reviewer_id and review_date.")
        if not sub.source_citations:
            raise IntakeValidationError("Cannot approve without source_citations for factual claims.")
        if contains_pii(sub.body_text):
            raise IntakeValidationError("Cannot approve content containing PII.")
        _, clean_err = clean_text(sub.body_text)
        if clean_err is not None:
            raise IntakeValidationError(f"Content failed cleaning check: {clean_err}")
    sub.approval_status = target_status


def integrate_approved_submissions(
    submissions: List[OriginalContentSubmission],
    seed: int = 42,
) -> Tuple[List[DatasetRecord], Dict[str, Any]]:
    """
    Convert only APPROVED_FOR_CORPUS submissions into DatasetRecords and run
    the Phase 2 cleaning, deduplication, and leakage-free splitting pipeline.
    """
    raw_records: List[DatasetRecord] = []
    registry_stub: Dict[str, Dict[str, Any]] = {}

    for sub in submissions:
        validate_submission_schema(sub)
        if sub.approval_status != "APPROVED_FOR_CORPUS":
            continue
        if sub.sha256_hash != sub.compute_content_hash():
            raise IntakeValidationError(f"SHA-256 mismatch for submission '{sub.content_id}'.")
        src_id = f"original_{sub.content_id}"
        registry_stub[src_id] = {"source_id": src_id, "approved_for_ingestion": True}
        raw_records.append(
            DatasetRecord(
                record_id=sub.content_id,
                source_id=src_id,
                source_document=sub.content_id,
                language=sub.language,
                domain=sub.domain,
                content_type=sub.content_type,
                raw_text=sub.body_text,
                license_status="approved",
            )
        )

    if not raw_records:
        return [], {
            "total_input_records": 0,
            "approved_records": 0,
            "excluded_records": 0,
            "exclusion_reasons": {},
            "language_distribution": {"en": 0, "hi": 0, "gu": 0},
            "split_distribution": {"train": 0, "val": 0, "test": 0},
            "cross_split_document_overlap": 0,
        }

    return process_records(raw_records, registry_stub, seed=seed)

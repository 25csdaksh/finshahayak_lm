"""Local contributor submission intake and review queue export for FinSahayakLM V2."""

from typing import Any, Dict, List

from data.corpus_ops import screen_pii
from data.original_content import (
    IntakeValidationError,
    OriginalContentSubmission,
    validate_submission_schema,
)


def import_submission_payload(payload: Dict[str, Any]) -> OriginalContentSubmission:
    """
    Validate and import a contributor submission payload as SUBMITTED.
    Never auto-approves imported records.
    """
    required = [
        "content_id",
        "assignment_id",
        "contributor_id",
        "language",
        "topic",
        "body_text",
        "authorship_declaration",
        "rights_declaration",
        "source_citations",
        "created_date",
    ]
    for key in required:
        if key not in payload or payload[key] in (None, "", []):
            raise IntakeValidationError(f"Submission missing required field: '{key}'")

    if payload["authorship_declaration"] is not True:
        raise IntakeValidationError("authorship_declaration must be True.")
    if payload["rights_declaration"] is not True:
        raise IntakeValidationError("rights_declaration must be True.")

    sub = OriginalContentSubmission(
        content_id=str(payload["content_id"]),
        title=str(payload["topic"]),
        language=str(payload["language"]),
        domain=str(payload.get("domain", "personal_finance")),
        content_type=str(payload.get("content_type", "educational_guide")),
        author_id=str(payload["contributor_id"]),
        authorship_declaration=True,
        rights_declaration=True,
        license_evidence_ref=str(payload.get("license_evidence_ref", f"contrib_decl_{payload['assignment_id']}")),
        created_date=str(payload["created_date"]),
        source_citations=list(payload["source_citations"]),
        approval_status="SUBMITTED",
        body_text=str(payload["body_text"]),
    )
    sub.sha256_hash = sub.compute_content_hash()
    validate_submission_schema(sub)
    return sub


def build_review_queue(submissions: List[OriginalContentSubmission]) -> List[Dict[str, Any]]:
    """Build structured review queue with PII screening and declaration status."""
    queue: List[Dict[str, Any]] = []
    for s in submissions:
        pii = screen_pii(s.body_text)
        queue.append(
            {
                "content_id": s.content_id,
                "author_id": s.author_id,
                "language": s.language,
                "approval_status": s.approval_status,
                "authorship_declared": s.authorship_declaration,
                "rights_declared": s.rights_declaration,
                "fact_check_status": s.fact_check_status,
                "pii_detected": pii["pii_detected"],
                "sha256_hash": s.sha256_hash,
            }
        )
    return queue

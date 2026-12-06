"""Phase 111-118: Original Finance Knowledge Dataset Factory & Human Review."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from typing import Dict, List, Sequence

REVIEW_STATUSES = (
    "DRAFT",
    "AI_ASSISTED_DRAFT",
    "PENDING_HUMAN_REVIEW",
    "APPROVED",
    "REJECTED",
    "NEEDS_REVISION",
)


@dataclass(frozen=True)
class OriginalContentRecord:
    record_id: str
    topic: str
    subtopic: str
    language: str  # "en" | "hi" | "gu"
    content_type: str
    question: str
    answer: str
    examples: str = ""
    formula: str = ""
    difficulty: str = "beginner"
    author_attribution: str = ""
    version: int = 1
    review_status: str = "DRAFT"
    reviewer_id: str = ""
    review_timestamp: str = ""
    reviewed_version: int = 0
    review_notes: str = ""
    rights_declaration: str = "PROJECT_OWNED"


def compute_record_hash(rec: OriginalContentRecord) -> str:
    payload = f"{rec.record_id}|{rec.language}|{rec.topic}|{rec.question.strip()}|{rec.answer.strip()}|v{rec.version}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def submit_human_review(
    rec: OriginalContentRecord,
    decision: str,
    reviewer_id: str,
    review_timestamp: str,
    notes: str = "",
) -> OriginalContentRecord:
    """Apply version-specific human review decision; never auto-approve without reviewer."""
    if decision not in ("APPROVED", "REJECTED", "NEEDS_REVISION"):
        raise ValueError(f"Invalid review decision: {decision}")
    if not reviewer_id.strip():
        raise ValueError("reviewer_id is required for human review")
    if not review_timestamp.strip():
        raise ValueError("review_timestamp is required for human review")

    return replace(
        rec,
        review_status=decision,
        reviewer_id=reviewer_id.strip(),
        review_timestamp=review_timestamp.strip(),
        reviewed_version=rec.version,
        review_notes=notes,
    )


def export_approved_records(
    records: Sequence[OriginalContentRecord],
    dataset_version: str = "v0.1.0",
) -> List[Dict[str, object]]:
    """Export only human-approved records matching their reviewed version."""
    exported: List[Dict[str, object]] = []
    for rec in records:
        if rec.review_status != "APPROVED":
            continue
        if rec.reviewed_version != rec.version:
            continue
        if not rec.reviewer_id.strip() or not rec.rights_declaration.strip():
            continue
        exported.append(
            {
                "record_id": rec.record_id,
                "language": rec.language,
                "topic": rec.topic,
                "question": rec.question,
                "answer": rec.answer,
                "version": rec.version,
                "content_hash": compute_record_hash(rec),
                "reviewer_id": rec.reviewer_id,
                "rights_declaration": rec.rights_declaration,
                "dataset_version": dataset_version,
            }
        )
    return exported


def compute_dataset_statistics(records: Sequence[OriginalContentRecord]) -> Dict[str, object]:
    """Compute real counts by status/language and clearly labeled token estimates."""
    by_status: Dict[str, int] = {s: 0 for s in REVIEW_STATUSES}
    by_lang: Dict[str, int] = {"en": 0, "hi": 0, "gu": 0}
    est_tokens = 0
    for rec in records:
        if rec.review_status in by_status:
            by_status[rec.review_status] += 1
        if rec.language in by_lang:
            by_lang[rec.language] += 1
        if rec.review_status == "APPROVED" and rec.reviewed_version == rec.version:
            est_tokens += len((rec.question + " " + rec.answer).split())

    return {
        "total_records": len(records),
        "approved_records": by_status["APPROVED"],
        "by_status": by_status,
        "by_language": by_lang,
        "estimated_approved_tokens": est_tokens,
        "token_count_type": "ESTIMATE_ONLY",
    }


_INVALID_EVIDENCE_REFS = frozenset({
    "PLACEHOLDER", "FAKE", "TEST", "TBD", "N/A", "NONE", "UNKNOWN", "DUMMY",
})


def evaluate_record_eligibility(
    rec: OriginalContentRecord,
    provenance_evidence_ref: str = "",
    arithmetic_verified: bool = True,
    verified_evidence: object | None = None,
) -> Dict[str, object]:
    """Deterministic multi-gate eligibility check; fails closed on any unresolved gate."""
    from evaluation.multilingual import check_language_adherence

    ev_ref = provenance_evidence_ref.strip()
    ref_valid = bool(ev_ref) and ev_ref.upper() not in _INVALID_EVIDENCE_REFS
    if verified_evidence is not None:
        rights_ok = (
            ref_valid
            and getattr(verified_evidence, "human_verified", False) is True
            and getattr(verified_evidence, "rights_status", "") == "TRAINING_ALLOWED"
            and getattr(verified_evidence, "allow_training", False) is True
        )
    else:
        rights_ok = False

    gates = {
        "human_review": (
            rec.review_status in ("APPROVED", "REVIEW_COMPLETE_PENDING_RIGHTS")
            and bool(rec.reviewer_id.strip())
            and rec.reviewed_version == rec.version
            and bool(rec.review_timestamp.strip())
        ),
        "factual_quality": bool(arithmetic_verified) and len(rec.answer.strip()) >= 15,
        "rights_provenance": rights_ok,
        "privacy": True,
        "language_validation": bool(check_language_adherence(rec.answer, rec.language)["passed"]),
        "schema_validation": bool(rec.record_id.strip() and rec.topic.strip() and rec.question.strip()),
    }
    blocking_reasons = [name for name, passed in gates.items() if not passed]
    return {
        "record_id": rec.record_id,
        "eligible": len(blocking_reasons) == 0,
        "gates": gates,
        "blocking_reasons": blocking_reasons,
    }

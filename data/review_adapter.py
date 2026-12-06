"""Phase 32 integration adapter connecting owner_reviews.jsonl to ReviewedSubmission and acceptance_gate."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from data.acceptance_gate import evaluate_submission_acceptance
from data.review_workflow import ReviewedSubmission

SUPPORTED_DECISIONS = {
    "NEEDS_CORRECTION",
    "NEEDS_MORE_EVIDENCE",
    "REJECTED",
    "REVIEW_COMPLETE_PENDING_RIGHTS",
    "REVIEW_COMPLETE_PENDING_QUALITY_GATE",
}


class ReviewAdapterError(ValueError):
    """Raised when an owner-review JSONL record is malformed or unsupported."""


def adapt_owner_review_record(
    raw_rec: Dict[str, Any],
    body_text: str = "",
    language: str = "en",
    category: str = "personal_budgeting",
) -> Dict[str, Any]:
    """
    Convert a validated owner-review JSONL record into ReviewedSubmission
    and evaluate it through evaluate_submission_acceptance().
    Never mutates the source JSONL or auto-approves incomplete records.
    """
    for req in ("record_id", "reviewer_id", "claim_status", "decision", "rights_status", "privacy_status"):
        if not raw_rec.get(req):
            raise ReviewAdapterError(f"Missing required field: '{req}'")

    decision = raw_rec["decision"]
    if decision not in SUPPORTED_DECISIONS:
        raise ReviewAdapterError(f"Unsupported owner review decision: '{decision}'")

    rights_cleared = raw_rec["rights_status"] == "APPROVED"
    pii_cleared = raw_rec["privacy_status"] in {"REVIEWED", "PII_CLEARED"}
    fact_checked = raw_rec["claim_status"] == "verified" and bool(raw_rec.get("evidence_ref", "").strip())
    citations = [raw_rec["evidence_ref"]] if raw_rec.get("evidence_ref", "").strip() else []

    sub = ReviewedSubmission(
        record_id=raw_rec["record_id"],
        author_id="owner_draft",
        language=language,
        category=category,
        body_text=body_text or f"Staged content for {raw_rec['record_id']}",
        rights_cleared=rights_cleared,
        pii_cleared=pii_cleared,
        fact_checked=fact_checked,
        citations=citations,
    )

    reviewer = raw_rec["reviewer_id"]
    if decision == "REJECTED":
        sub.transition("CONTENT_REVIEW_PENDING", reviewer_id=reviewer)
        sub.transition("CONTENT_REJECTED", reviewer_id=reviewer, reason="Rejected in owner review")
    elif decision in {"NEEDS_CORRECTION", "NEEDS_MORE_EVIDENCE"}:
        sub.transition("CONTENT_REVIEW_PENDING", reviewer_id=reviewer)
    elif decision in {"REVIEW_COMPLETE_PENDING_RIGHTS", "REVIEW_COMPLETE_PENDING_QUALITY_GATE"}:
        sub.transition("CONTENT_REVIEW_PENDING", reviewer_id=reviewer)
        sub.transition("COMPLIANCE_REVIEW_PENDING", reviewer_id=reviewer)

    acceptance = evaluate_submission_acceptance(sub)
    return {
        "source_record_id": raw_rec["record_id"],
        "original_timestamp_utc": raw_rec.get("timestamp_utc", ""),
        "reviewer_id": reviewer,
        "adapter_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "reviewed_submission_status": sub.status,
        "acceptance_outcome": acceptance["outcome"],
        "export_eligible": acceptance["export_eligible"],
        "criteria_failed": acceptance["criteria_failed"],
    }


def load_and_adapt_jsonl(jsonl_path: Path) -> List[Dict[str, Any]]:
    """Read owner_reviews.jsonl, prevent duplicate IDs, and adapt each record."""
    if not jsonl_path.is_file():
        raise FileNotFoundError(f"Review JSONL not found: {jsonl_path}")

    seen: set[str] = set()
    results: List[Dict[str, Any]] = []
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ReviewAdapterError(f"Invalid JSONL line: {exc}") from exc
        rid = raw.get("record_id")
        if rid in seen:
            raise ReviewAdapterError(f"Duplicate review record_id in JSONL: '{rid}'")
        seen.add(rid)
        results.append(adapt_owner_review_record(raw))
    return results

"""Phase 11B truthful corpus status reporting and fail-closed readiness gate."""

from collections import Counter
from typing import Any, Dict, List

from data.review_workflow import ReviewedSubmission


def build_corpus_status_report(
    total_assignments: int,
    submissions: List[ReviewedSubmission],
) -> Dict[str, Any]:
    """Compute truthful corpus metrics from actual ReviewedSubmission objects."""
    return {
        "total_assignments": total_assignments,
        "total_submissions": len(submissions),
        "unique_contributors": len({s.author_id for s in submissions}),
        "counts_by_language": dict(Counter(s.language for s in submissions)),
        "counts_by_category": dict(Counter(s.category for s in submissions)),
        "pending_content_review": sum(1 for s in submissions if s.status in {"SUBMITTED", "CONTENT_REVIEW_PENDING"}),
        "pending_compliance_review": sum(1 for s in submissions if s.status == "COMPLIANCE_REVIEW_PENDING"),
        "approved_records": sum(1 for s in submissions if s.status == "APPROVED"),
        "rejected_records": sum(1 for s in submissions if s.status in {"CONTENT_REJECTED", "COMPLIANCE_REJECTED"}),
        "rights_cleared_records": sum(1 for s in submissions if s.rights_cleared),
        "pii_cleared_records": sum(1 for s in submissions if s.pii_cleared),
        "fact_checked_records": sum(1 for s in submissions if s.fact_checked),
        "export_eligible_records": sum(1 for s in submissions if s.is_export_eligible()),
        "revoked_records": sum(1 for s in submissions if s.status == "REVOKED"),
    }


def verify_training_readiness_gate(
    submissions: List[ReviewedSubmission],
    min_corpus_size: int = 1,
) -> Dict[str, Any]:
    """Fail-closed training readiness gate."""
    eligible = [s for s in submissions if s.is_export_eligible()]
    if len(eligible) < min_corpus_size:
        return {
            "ready": False,
            "status": "NOT_READY",
            "eligible_records": len(eligible),
            "reason": "Insufficient compliant, approved, rights-cleared records; external contributor activity required.",
        }
    return {
        "ready": True,
        "status": "READY",
        "eligible_records": len(eligible),
    }

"""Phase 19 deterministic corpus acceptance decision engine and fail-closed gate."""

from typing import Any, Dict, List

from data.review_workflow import ReviewedSubmission


def evaluate_submission_acceptance(sub: ReviewedSubmission) -> Dict[str, Any]:
    """
    Deterministically evaluate a ReviewedSubmission against acceptance criteria.
    Returns one of: ACCEPTED, PENDING_REVIEW, REJECTED, REQUIRES_REVISION, REVOKED.
    """
    passed: List[str] = []
    failed: List[str] = []

    if sub.rights_cleared:
        passed.append("rights_cleared")
    else:
        failed.append("rights_cleared")

    if sub.pii_cleared:
        passed.append("pii_cleared")
    else:
        failed.append("pii_cleared")

    if sub.fact_checked and sub.citations:
        passed.append("fact_checked_with_citations")
    else:
        failed.append("fact_checked_with_citations")

    if sub.current_hash() == sub.content_hash:
        passed.append("sha256_integrity")
    else:
        failed.append("sha256_integrity")

    if sub.status == "REVOKED":
        outcome = "REVOKED"
    elif sub.status in {"CONTENT_REJECTED", "COMPLIANCE_REJECTED"}:
        outcome = "REJECTED"
    elif sub.status == "APPROVED" and not failed:
        outcome = "ACCEPTED"
    else:
        outcome = "PENDING_REVIEW"

    return {
        "record_id": sub.record_id,
        "outcome": outcome,
        "criteria_passed": passed,
        "criteria_failed": failed,
        "export_eligible": outcome == "ACCEPTED" and sub.is_export_eligible(),
    }


def evaluate_corpus_acceptance_gate(
    submissions: List[ReviewedSubmission],
    min_accepted: int = 1,
) -> Dict[str, Any]:
    """Fail-closed corpus acceptance gate with independent readiness decisions."""
    if not submissions:
        return {
            "candidate_records": 0,
            "accepted_records": 0,
            "corpus_acceptance": "CORPUS_ACCEPTANCE_NOT_READY",
            "dataset_export": "DATASET_EXPORT_NOT_READY",
            "tokenizer": "TOKENIZER_NOT_READY",
            "pretraining": "PRETRAINING_NOT_READY",
        }

    decisions = [evaluate_submission_acceptance(s) for s in submissions]
    accepted = sum(1 for d in decisions if d["outcome"] == "ACCEPTED")
    ready = accepted >= min_accepted

    return {
        "candidate_records": len(submissions),
        "accepted_records": accepted,
        "corpus_acceptance": "CORPUS_ACCEPTANCE_READY" if ready else "CORPUS_ACCEPTANCE_NOT_READY",
        "dataset_export": "DATASET_EXPORT_READY" if ready else "DATASET_EXPORT_NOT_READY",
        "tokenizer": "TOKENIZER_NOT_READY",  # Independent gate; requires full multilingual coverage
        "pretraining": "PRETRAINING_NOT_READY",  # Independent gate; requires pretraining-scale corpus
    }

"""Phase 20 unified end-to-end submission pipeline orchestration."""

from typing import Any, Dict

from data.acceptance_gate import evaluate_submission_acceptance
from data.corpus_ops import screen_pii
from data.intake import import_submission_payload
from data.quality_rubric import evaluate_content_rubric
from data.review_workflow import ReviewedSubmission


def run_e2e_submission_pipeline(
    payload: Dict[str, Any],
    content_reviewer: str,
    compliance_reviewer: str,
    rubric_scores: Dict[str, float],
    is_test_only: bool = False,
) -> Dict[str, Any]:
    """
    Execute the end-to-end submission lifecycle:
    Intake -> PII -> Content Review -> Compliance Review -> Quality Rubric -> Acceptance.
    TEST_ONLY fixtures are strictly isolated and never eligible for production export.
    """
    imported = import_submission_payload(payload)
    pii = screen_pii(imported.body_text)
    rubric = evaluate_content_rubric(rubric_scores, imported.body_text)

    rev = ReviewedSubmission(
        record_id=imported.content_id,
        author_id=imported.author_id,
        language=imported.language,
        category=imported.domain,
        body_text=imported.body_text,
        rights_cleared=imported.rights_declaration,
        pii_cleared=not pii["pii_detected"],
        fact_checked=rubric["passed"],
        citations=imported.source_citations,
        content_hash=imported.sha256_hash,
    )

    rev.transition("CONTENT_REVIEW_PENDING", reviewer_id=content_reviewer)
    rev.transition("COMPLIANCE_REVIEW_PENDING", reviewer_id=content_reviewer)
    rev.transition("APPROVED", reviewer_id=compliance_reviewer)

    acceptance = evaluate_submission_acceptance(rev)
    production_export_eligible = (not is_test_only) and acceptance["export_eligible"]

    return {
        "record_id": rev.record_id,
        "test_only": is_test_only,
        "pii_detected": pii["pii_detected"],
        "rubric_passed": rubric["passed"],
        "acceptance_outcome": acceptance["outcome"],
        "production_export_eligible": production_export_eligible,
        "audit_events_count": len(rev.audit_events),
    }

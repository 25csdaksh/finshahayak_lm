"""Tests for FinSahayakLM V2 Phases 201-210: Human Review & Dataset Eligibility Gate."""
from __future__ import annotations

from data.original_factory import (
    OriginalContentRecord,
    evaluate_record_eligibility,
    submit_human_review,
)
from data.source_registry import RightsEvidence


def test_draft_and_missing_evidence_block_eligibility() -> None:
    draft = OriginalContentRecord(
        record_id="PILOT-EN-001",
        topic="banking",
        subtopic="savings",
        language="en",
        content_type="explanation",
        question="What is a savings account?",
        answer="A savings account is a deposit account for keeping money safely.",
        review_status="AI_ASSISTED_DRAFT",
        rights_declaration="PROJECT_OWNED",
    )
    res_draft = evaluate_record_eligibility(draft, provenance_evidence_ref="author-log-1")
    assert res_draft["eligible"] is False
    assert "human_review" in res_draft["blocking_reasons"]

    approved = submit_human_review(draft, "APPROVED", reviewer_id="owner_1", review_timestamp="2026-12-06")
    # PROJECT_OWNED alone without provenance_evidence_ref must still block
    res_no_ev = evaluate_record_eligibility(approved, provenance_evidence_ref="")
    assert res_no_ev["eligible"] is False
    assert "rights_provenance" in res_no_ev["blocking_reasons"]

    res_bad_math = evaluate_record_eligibility(approved, provenance_evidence_ref="author-log-1", arithmetic_verified=False)
    assert res_bad_math["eligible"] is False
    assert "factual_quality" in res_bad_math["blocking_reasons"]

    verified_ev = RightsEvidence(
        source_id="S1",
        rights_status="TRAINING_ALLOWED",
        evidence_ref="author-log-1",
        human_verified=True,
        allow_training=True,
    )
    res_ok = evaluate_record_eligibility(
        approved,
        provenance_evidence_ref="author-log-1",
        arithmetic_verified=True,
        verified_evidence=verified_ev,
    )
    assert res_ok["eligible"] is True
    assert res_ok["blocking_reasons"] == []

    # Omitting verified_evidence must fail closed even with non-empty provenance_evidence_ref
    res_omitted = evaluate_record_eligibility(approved, provenance_evidence_ref="author-log-1")
    assert res_omitted["eligible"] is False
    assert "rights_provenance" in res_omitted["blocking_reasons"]

    res_fake = evaluate_record_eligibility(approved, provenance_evidence_ref="FAKE")
    assert res_fake["eligible"] is False
    assert "rights_provenance" in res_fake["blocking_reasons"]

    unverified_ev = RightsEvidence(source_id="S1", rights_status="PERMISSION_PENDING", human_verified=False)
    res_unv = evaluate_record_eligibility(approved, provenance_evidence_ref="author-log-1", verified_evidence=unverified_ev)
    assert res_unv["eligible"] is False
    assert "rights_provenance" in res_unv["blocking_reasons"]

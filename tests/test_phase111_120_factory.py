"""Tests for FinSahayakLM V2 Phases 111-120: Original Content Dataset Factory."""
from __future__ import annotations

from dataclasses import replace

import pytest

from data.original_factory import (
    OriginalContentRecord,
    compute_dataset_statistics,
    compute_record_hash,
    export_approved_records,
    submit_human_review,
)


def test_ai_assisted_and_pending_cannot_export() -> None:
    draft = OriginalContentRecord(
        record_id="ORIG-001",
        topic="upi",
        subtopic="limits",
        language="en",
        content_type="qa",
        question="What is UPI?",
        answer="UPI is an instant real-time payment system.",
        review_status="AI_ASSISTED_DRAFT",
    )
    assert export_approved_records([draft]) == []

    with pytest.raises(ValueError):
        submit_human_review(draft, "APPROVED", reviewer_id="", review_timestamp="2026-12-06")


def test_version_specific_approval_and_rejection_exclusion() -> None:
    rec = OriginalContentRecord(
        record_id="ORIG-002",
        topic="savings",
        subtopic="interest",
        language="en",
        content_type="qa",
        question="What is simple interest?",
        answer="Simple interest is calculated only on the principal amount.",
        review_status="PENDING_HUMAN_REVIEW",
    )
    approved = submit_human_review(rec, "APPROVED", reviewer_id="owner_1", review_timestamp="2026-12-06")
    assert len(export_approved_records([approved])) == 1

    # Bumping version invalidates prior approval
    edited = replace(approved, version=2, answer="Updated answer.")
    assert export_approved_records([edited]) == []

    rejected = submit_human_review(rec, "REJECTED", reviewer_id="owner_1", review_timestamp="2026-12-06")
    assert export_approved_records([rejected]) == []


def test_reproducible_hash_and_statistics() -> None:
    rec = OriginalContentRecord(
        record_id="ORIG-003",
        topic="emi",
        subtopic="formula",
        language="hi",
        content_type="qa",
        question="ईएमआई क्या है?",
        answer="ईएमआई मासिक किस्त है।",
    )
    assert compute_record_hash(rec) == compute_record_hash(rec)
    stats = compute_dataset_statistics([rec])
    assert stats["approved_records"] == 0
    assert stats["token_count_type"] == "ESTIMATE_ONLY"

"""Tests for FinSahayakLM V2 Phase 257: Original Finance Corpus Authoring Studio."""
from __future__ import annotations

from pathlib import Path

import pytest

from data.authoring_studio import bump_draft_version, create_draft_record, list_drafts, validate_draft_quality
from data.original_factory import OriginalContentRecord, export_approved_records, submit_human_review


def test_create_draft_and_script_validation() -> None:
    row = create_draft_record(
        record_id="STUDIO-EN-001",
        topic="banking",
        subtopic="savings",
        language="en",
        content_type="explanation",
        question="What is a recurring deposit?",
        answer="A recurring deposit allows regular monthly savings for a fixed tenure.",
        ai_assisted=True,
    )
    assert row["review_status"] == "AI_ASSISTED_DRAFT"
    assert len(row["content_hash"]) == 64

    with pytest.raises(ValueError, match="script"):
        create_draft_record(
            record_id="STUDIO-GU-BAD",
            topic="banking",
            subtopic="savings",
            language="gu",
            content_type="explanation",
            question="Q",
            answer="English only text",
        )


def test_bump_draft_version_invalidates_review() -> None:
    rec = OriginalContentRecord(
        record_id="STUDIO-EN-002",
        topic="upi",
        subtopic="safety",
        language="en",
        content_type="safety",
        question="What is UPI PIN?",
        answer="UPI PIN authorizes outgoing payments.",
    )
    approved = submit_human_review(rec, "APPROVED", reviewer_id="owner_1", review_timestamp="2026-12-06")
    assert len(export_approved_records([approved])) == 1

    bumped = bump_draft_version(approved, "UPI PIN authorizes outgoing payments and must stay private.")
    assert bumped.version == 2
    assert bumped.review_status == "DRAFT"
    assert export_approved_records([bumped]) == []


def test_list_drafts_and_quality_validation() -> None:
    gu_rows = list_drafts(Path("data/staging_pilot_corpus.jsonl"), language="gu")
    assert len(gu_rows) == 4
    short_rec = OriginalContentRecord("T1", "banking", "s", "en", "qa", "Q?", "Too short.")
    q = validate_draft_quality(short_rec)
    assert q["passed_heuristics"] is False
    assert "SHORT_ANSWER" in q["warnings"]
    assert q["human_review_still_required"] is True

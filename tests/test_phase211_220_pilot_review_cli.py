"""Tests for FinSahayakLM V2 Phases 211-220: Pilot Owner Review CLI."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from data.pilot_review_cli import compute_review_dashboard, load_pilot_records, submit_pilot_review


def test_pilot_review_cli_audit_trail_and_fail_closed(tmp_path: Path) -> None:
    audit_file = tmp_path / "pilot_owner_reviews.jsonl"
    rows = load_pilot_records()
    assert len(rows) == 14

    with pytest.raises(ValueError):
        submit_pilot_review("PILOT-EN-001", "", "NEEDS_MORE_EVIDENCE", audit_path=audit_file)

    entry = submit_pilot_review(
        record_id="PILOT-EN-001",
        reviewer_id="owner_1",
        decision="REVIEW_COMPLETE_PENDING_RIGHTS",
        evidence_ref="",
        notes="Content clear; awaiting provenance ref.",
        audit_path=audit_file,
    )
    assert entry["previous_state"] == "AI_ASSISTED_DRAFT"
    assert entry["new_state"] == "REVIEW_COMPLETE_PENDING_RIGHTS"
    assert entry["eligibility"]["gates"]["human_review"] is True
    assert entry["eligibility"]["gates"]["rights_provenance"] is False
    assert entry["eligibility"]["eligible"] is False
    assert entry["eligibility"]["blocking_reasons"] == ["rights_provenance"]
    assert audit_file.exists()
    saved = json.loads(audit_file.read_text(encoding="utf-8").strip())
    assert saved["reviewer_id"] == "owner_1"

    dash = compute_review_dashboard(audit_path=audit_file)
    assert dash["total_staging_records"] == 14
    assert dash["reviewed"] == 1
    assert dash["rights_pending"] == 1
    assert dash["eligible"] == 0


@pytest.mark.parametrize("bad_id", ["YOUR_REAL_ID", "YOUR_ACTUAL_ID", "REAL_REVIEWER_ID", "TEST", "PLACEHOLDER"])
def test_placeholder_reviewer_ids_rejected(tmp_path: Path, bad_id: str) -> None:
    audit_file = tmp_path / "pilot_owner_reviews.jsonl"
    with pytest.raises(ValueError, match="Invalid or placeholder reviewer_id"):
        submit_pilot_review("PILOT-EN-001", bad_id, "NEEDS_MORE_EVIDENCE", audit_path=audit_file)

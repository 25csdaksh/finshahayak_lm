"""Tests for FinSahayakLM V2 Phases 191-200: Pilot Draft Corpus & Quality Control."""
from __future__ import annotations

import json
from pathlib import Path

from data.original_factory import OriginalContentRecord, export_approved_records
from evaluation.multilingual import check_language_adherence


def test_pilot_corpus_jsonl_integrity_and_no_auto_approval() -> None:
    path = Path("data/staging_pilot_corpus.jsonl")
    assert path.exists()
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 14

    records = []
    hashes = set()
    for r in rows:
        assert r["review_status"] == "AI_ASSISTED_DRAFT"
        assert check_language_adherence(r["answer"], r["language"])["passed"] is True
        hashes.add(r["content_hash"])
        r_clean = {k: v for k, v in r.items() if k != "content_hash"}
        records.append(OriginalContentRecord(**r_clean))

    # 0 duplicates
    assert len(hashes) == len(rows)
    # 0 auto-approved
    assert export_approved_records(records) == []

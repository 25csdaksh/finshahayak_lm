"""Phase 32 owner review integration adapter tests."""

import json
import tempfile
import unittest
from pathlib import Path

from data.review_adapter import (
    ReviewAdapterError,
    adapt_owner_review_record,
    load_and_adapt_jsonl,
)

ROOT = Path(__file__).resolve().parent.parent


class TestPhase32ReviewAdapter(unittest.TestCase):
    def test_actual_owner_reviews_jsonl_remains_blocked(self) -> None:
        results = load_and_adapt_jsonl(ROOT / "reports" / "owner_reviews.jsonl")
        self.assertEqual(len(results), 1)
        r = results[0]
        self.assertEqual(r["source_record_id"], "DRAFT-001")
        self.assertEqual(r["acceptance_outcome"], "PENDING_REVIEW")
        self.assertFalse(r["export_eligible"])

    def test_invalid_jsonl_missing_reviewer_and_invalid_decision(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_jsonl = Path(tmpdir) / "bad.jsonl"
            bad_jsonl.write_text("{not valid json\n", encoding="utf-8")
            with self.assertRaises(ReviewAdapterError):
                load_and_adapt_jsonl(bad_jsonl)

        with self.assertRaises(ReviewAdapterError):
            adapt_owner_review_record({"record_id": "DRAFT-001", "decision": "NEEDS_MORE_EVIDENCE"})

        with self.assertRaises(ReviewAdapterError):
            adapt_owner_review_record({
                "record_id": "DRAFT-001",
                "reviewer_id": "owner_1",
                "claim_status": "verified",
                "decision": "AUTO_APPROVE_NOW",
                "rights_status": "APPROVED",
                "privacy_status": "REVIEWED",
            })

    def test_duplicate_processing_blocked(self) -> None:
        rec = {
            "record_id": "DRAFT-001",
            "reviewer_id": "owner_1",
            "claim_status": "needs_further_verification",
            "decision": "NEEDS_MORE_EVIDENCE",
            "rights_status": "PENDING_OWNER_REVIEW",
            "privacy_status": "REVIEWED",
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            dup_jsonl = Path(tmpdir) / "dup.jsonl"
            dup_jsonl.write_text(json.dumps(rec) + "\n" + json.dumps(rec) + "\n", encoding="utf-8")
            with self.assertRaises(ReviewAdapterError):
                load_and_adapt_jsonl(dup_jsonl)


if __name__ == "__main__":
    unittest.main()

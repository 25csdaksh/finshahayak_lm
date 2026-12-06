"""Phase 30 owner review CLI and evidence validation tests."""

import json
import tempfile
import unittest
from pathlib import Path

from data.owner_review_cli import (
    OwnerReviewError,
    create_owner_review_record,
    main as owner_cli_main,
)


class TestPhase30OwnerReview(unittest.TestCase):
    def test_cli_list_and_inspect_drafts(self) -> None:
        self.assertEqual(owner_cli_main(["list"]), 0)
        self.assertEqual(owner_cli_main(["inspect", "--id", "DRAFT-001"]), 0)
        self.assertEqual(owner_cli_main(["inspect", "--id", "DRAFT-999"]), 1)

    def test_review_validation_and_missing_evidence(self) -> None:
        with self.assertRaises(OwnerReviewError):
            create_owner_review_record("DRAFT-001", "", "verified", "REVIEW_COMPLETE_PENDING_RIGHTS", "url")
        with self.assertRaises(OwnerReviewError):
            create_owner_review_record("DRAFT-001", "owner_1", "verified", "REVIEW_COMPLETE_PENDING_RIGHTS", "")
        with self.assertRaises(OwnerReviewError):
            create_owner_review_record(
                "DRAFT-001", "owner_1", "needs_further_verification", "NEEDS_MORE_EVIDENCE",
                existing_ids={"DRAFT-001"},
            )

    def test_valid_review_never_auto_approves_production(self) -> None:
        rec = create_owner_review_record(
            "DRAFT-001",
            "owner_1",
            "needs_further_verification",
            "REVIEW_COMPLETE_PENDING_RIGHTS",
        )
        self.assertFalse(rec["production_approved"])
        self.assertEqual(rec["decision"], "REVIEW_COMPLETE_PENDING_RIGHTS")

    def test_cli_create_review_and_duplicate_prevention(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out_file = Path(tmpdir) / "reviews.jsonl"
            rc = owner_cli_main([
                "create-review",
                "--id", "DRAFT-001",
                "--reviewer-id", "owner_test",
                "--claim-status", "needs_further_verification",
                "--decision", "NEEDS_MORE_EVIDENCE",
                "--output", str(out_file),
            ])
            self.assertEqual(rc, 0)
            self.assertTrue(out_file.is_file())
            saved = json.loads(out_file.read_text(encoding="utf-8").strip())
            self.assertFalse(saved["production_approved"])

            # Duplicate review for same ID must fail
            rc_dup = owner_cli_main([
                "create-review",
                "--id", "DRAFT-001",
                "--reviewer-id", "owner_test",
                "--claim-status", "needs_further_verification",
                "--decision", "NEEDS_MORE_EVIDENCE",
                "--output", str(out_file),
            ])
            self.assertEqual(rc_dup, 1)

            # Verified without evidence_ref must fail
            rc_no_ev = owner_cli_main([
                "create-review",
                "--id", "DRAFT-002",
                "--reviewer-id", "owner_test",
                "--claim-status", "verified",
                "--decision", "REVIEW_COMPLETE_PENDING_RIGHTS",
            ])
            self.assertEqual(rc_no_ev, 1)


if __name__ == "__main__":
    unittest.main()

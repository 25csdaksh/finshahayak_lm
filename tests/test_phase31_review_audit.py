"""Phase 31 audit tests for reports/owner_reviews.jsonl and qualification blocking."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestPhase31ReviewAudit(unittest.TestCase):
    def test_owner_reviews_jsonl_valid_and_blocked(self) -> None:
        jsonl_path = ROOT / "reports" / "owner_reviews.jsonl"
        self.assertTrue(jsonl_path.is_file(), "reports/owner_reviews.jsonl must exist")
        lines = [l for l in jsonl_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertGreaterEqual(len(lines), 1)

        rec = json.loads(lines[0])
        self.assertEqual(rec["record_id"], "DRAFT-001")
        self.assertEqual(rec["reviewer_id"], "owner_1")
        self.assertEqual(rec["decision"], "NEEDS_MORE_EVIDENCE")
        self.assertEqual(rec["rights_status"], "PENDING_OWNER_REVIEW")
        self.assertFalse(rec["production_approved"])


if __name__ == "__main__":
    unittest.main()

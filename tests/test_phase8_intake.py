"""Phase 8 contributor submission intake and review queue tests."""

import unittest

from data.intake import build_review_queue, import_submission_payload
from data.original_content import IntakeValidationError


class TestPhase8Intake(unittest.TestCase):
    def _valid_payload(self) -> dict:
        return {
            "content_id": "sub_001",
            "assignment_id": "ASN-001",
            "contributor_id": "contrib_01",
            "language": "en",
            "topic": "UPI Safety",
            "body_text": "Never share your UPI PIN or OTP with anyone.",
            "authorship_declaration": True,
            "rights_declaration": True,
            "source_citations": ["NPCI UPI Safety"],
            "created_date": "2026-12-04",
        }

    def test_import_never_auto_approves_and_computes_hash(self) -> None:
        sub = import_submission_payload(self._valid_payload())
        self.assertEqual(sub.approval_status, "SUBMITTED")
        self.assertEqual(len(sub.sha256_hash), 64)

    def test_missing_declarations_rejected(self) -> None:
        bad = self._valid_payload()
        bad["rights_declaration"] = False
        with self.assertRaises(IntakeValidationError):
            import_submission_payload(bad)

        bad2 = self._valid_payload()
        del bad2["source_citations"]
        with self.assertRaises(IntakeValidationError):
            import_submission_payload(bad2)

    def test_review_queue_and_empty_intake(self) -> None:
        self.assertEqual(build_review_queue([]), [])
        sub = import_submission_payload(self._valid_payload())
        q = build_review_queue([sub])
        self.assertEqual(len(q), 1)
        self.assertEqual(q[0]["approval_status"], "SUBMITTED")
        self.assertFalse(q[0]["pii_detected"])


if __name__ == "__main__":
    unittest.main()

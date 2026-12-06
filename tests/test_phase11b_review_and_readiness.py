"""Phase 11B review workflow, security, and readiness gate tests."""

import unittest

from data.corpus_status import build_corpus_status_report, verify_training_readiness_gate
from data.review_workflow import ReviewedSubmission, ReviewWorkflowError


class TestPhase11BReviewAndReadiness(unittest.TestCase):
    def _make_sub(self) -> ReviewedSubmission:
        return ReviewedSubmission(
            record_id="r_11b",
            author_id="author_1",
            language="en",
            category="upi_digital_payments",
            body_text="Never share your UPI PIN or OTP.",
            rights_cleared=True,
            pii_cleared=True,
            fact_checked=True,
            citations=["NPCI UPI Safety"],
        )

    def test_invalid_transitions_and_self_approval_blocked(self) -> None:
        sub = self._make_sub()
        with self.assertRaises(ReviewWorkflowError):
            sub.transition("APPROVED", reviewer_id="rev_1")  # cannot skip states
        sub.transition("CONTENT_REVIEW_PENDING", reviewer_id="rev_1")
        sub.transition("COMPLIANCE_REVIEW_PENDING", reviewer_id="rev_1")
        with self.assertRaises(ReviewWorkflowError):
            sub.transition("APPROVED", reviewer_id="author_1")  # self-approval blocked

    def test_content_modification_after_approval_invalidates_export(self) -> None:
        sub = self._make_sub()
        sub.transition("CONTENT_REVIEW_PENDING", reviewer_id="rev_1")
        sub.transition("COMPLIANCE_REVIEW_PENDING", reviewer_id="rev_1")
        sub.transition("APPROVED", reviewer_id="rev_2")
        self.assertTrue(sub.is_export_eligible())

        # Modify content without re-submission -> must invalidate export eligibility
        sub.body_text = "Modified unauthorized text."
        self.assertFalse(sub.is_export_eligible())

    def test_rejection_resubmission_preserves_history_and_revocation(self) -> None:
        sub = self._make_sub()
        sub.transition("CONTENT_REVIEW_PENDING", reviewer_id="rev_1")
        sub.transition("CONTENT_REJECTED", reviewer_id="rev_1", reason="Needs clearer example")
        self.assertFalse(sub.is_export_eligible())

        sub.resubmit("Never share your UPI PIN or OTP with anyone, including bank callers.")
        self.assertEqual(sub.status, "SUBMITTED")
        self.assertEqual(len(sub.revision_history), 1)
        self.assertGreaterEqual(len(sub.audit_events), 3)

        sub.transition("CONTENT_REVIEW_PENDING", reviewer_id="rev_1")
        sub.transition("COMPLIANCE_REVIEW_PENDING", reviewer_id="rev_1")
        sub.transition("APPROVED", reviewer_id="rev_2")
        sub.transition("REVOKED", reviewer_id="admin_1", reason="Rights withdrawn")
        self.assertFalse(sub.is_export_eligible())

    def test_zero_and_noncompliant_corpus_readiness_rejected(self) -> None:
        r0 = verify_training_readiness_gate([], min_corpus_size=1)
        self.assertFalse(r0["ready"])
        self.assertEqual(r0["status"], "NOT_READY")

        sub = self._make_sub()  # stays SUBMITTED (not approved)
        r1 = verify_training_readiness_gate([sub], min_corpus_size=1)
        self.assertFalse(r1["ready"])

        status_rep = build_corpus_status_report(3, [])
        self.assertEqual(status_rep["total_submissions"], 0)
        self.assertEqual(status_rep["export_eligible_records"], 0)


if __name__ == "__main__":
    unittest.main()

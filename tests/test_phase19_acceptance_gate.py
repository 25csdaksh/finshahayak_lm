"""Phase 19 corpus acceptance decision engine and gate tests."""

import unittest

from data.acceptance_gate import (
    evaluate_corpus_acceptance_gate,
    evaluate_submission_acceptance,
)
from data.review_workflow import ReviewedSubmission


class TestPhase19AcceptanceGate(unittest.TestCase):
    def test_empty_corpus_all_gates_not_ready(self) -> None:
        res = evaluate_corpus_acceptance_gate([])
        self.assertEqual(res["accepted_records"], 0)
        self.assertEqual(res["corpus_acceptance"], "CORPUS_ACCEPTANCE_NOT_READY")
        self.assertEqual(res["dataset_export"], "DATASET_EXPORT_NOT_READY")
        self.assertEqual(res["tokenizer"], "TOKENIZER_NOT_READY")
        self.assertEqual(res["pretraining"], "PRETRAINING_NOT_READY")

    def test_submission_acceptance_outcomes(self) -> None:
        sub = ReviewedSubmission(
            "s1", "a1", "en", "banking", "Savings account basics.",
            rights_cleared=True, pii_cleared=True, fact_checked=True, citations=["RBI"],
        )
        self.assertEqual(evaluate_submission_acceptance(sub)["outcome"], "PENDING_REVIEW")

        sub.transition("CONTENT_REVIEW_PENDING", "rev1")
        sub.transition("COMPLIANCE_REVIEW_PENDING", "rev1")
        sub.transition("APPROVED", "rev2")
        d = evaluate_submission_acceptance(sub)
        self.assertEqual(d["outcome"], "ACCEPTED")
        self.assertTrue(d["export_eligible"])

        gate = evaluate_corpus_acceptance_gate([sub], min_accepted=1)
        self.assertEqual(gate["corpus_acceptance"], "CORPUS_ACCEPTANCE_READY")
        self.assertEqual(gate["tokenizer"], "TOKENIZER_NOT_READY")
        self.assertEqual(gate["pretraining"], "PRETRAINING_NOT_READY")


if __name__ == "__main__":
    unittest.main()

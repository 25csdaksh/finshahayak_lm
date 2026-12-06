"""Phase 16 finance content quality rubric tests."""

import unittest

from data.quality_rubric import QualityRubricConfig, evaluate_content_rubric


class TestPhase16QualityRubric(unittest.TestCase):
    def test_empty_scores_returns_not_available(self) -> None:
        res = evaluate_content_rubric({}, "Sample text")
        self.assertEqual(res["average_score"], "NOT_AVAILABLE")
        self.assertFalse(res["passed"])

    def test_high_risk_claim_flagged_and_blocked(self) -> None:
        scores = {"originality": 1.0, "clarity": 0.9, "indian_context": 0.9}
        res = evaluate_content_rubric(scores, "This scheme offers guaranteed return every month.")
        self.assertFalse(res["passed"])
        self.assertIn("guaranteed return", res["high_risk_flags"])

    def test_clean_educational_content_passes_rubric(self) -> None:
        scores = {"originality": 0.9, "clarity": 0.85, "indian_context": 0.9}
        res = evaluate_content_rubric(scores, "UPI PIN should never be shared.", QualityRubricConfig())
        self.assertTrue(res["passed"])
        self.assertEqual(res["high_risk_flags"], [])


if __name__ == "__main__":
    unittest.main()

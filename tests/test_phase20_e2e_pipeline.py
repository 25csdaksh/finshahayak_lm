"""Phase 20 end-to-end pipeline integration tests (TEST_ONLY fixtures)."""

import unittest

from data.acceptance_gate import evaluate_corpus_acceptance_gate
from data.e2e_pipeline import run_e2e_submission_pipeline


class TestPhase20E2EPipeline(unittest.TestCase):
    def test_e2e_test_only_fixture_isolated_from_production_export(self) -> None:
        payload = {
            "content_id": "TEST_ONLY_E2E_001",
            "assignment_id": "ASN-001",
            "contributor_id": "test_contrib_01",
            "language": "en",
            "topic": "UPI Safety",
            "domain": "upi_digital_payments",
            "body_text": "Never share your UPI PIN or OTP with anyone.",
            "authorship_declaration": True,
            "rights_declaration": True,
            "source_citations": ["NPCI UPI Safety"],
            "created_date": "2026-12-04",
        }
        res = run_e2e_submission_pipeline(
            payload=payload,
            content_reviewer="rev_content_1",
            compliance_reviewer="rev_compliance_1",
            rubric_scores={"originality": 1.0, "clarity": 0.9},
            is_test_only=True,
        )
        self.assertTrue(res["test_only"])
        self.assertEqual(res["acceptance_outcome"], "ACCEPTED")
        self.assertFalse(res["production_export_eligible"])

    def test_empty_production_corpus_remains_not_ready(self) -> None:
        gate = evaluate_corpus_acceptance_gate([])
        self.assertEqual(gate["corpus_acceptance"], "CORPUS_ACCEPTANCE_NOT_READY")
        self.assertEqual(gate["dataset_export"], "DATASET_EXPORT_NOT_READY")
        self.assertEqual(gate["tokenizer"], "TOKENIZER_NOT_READY")
        self.assertEqual(gate["pretraining"], "PRETRAINING_NOT_READY")


if __name__ == "__main__":
    unittest.main()

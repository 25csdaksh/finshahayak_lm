"""Phase 14 corpus quality assessment and tokenizer readiness gate tests."""

import unittest

from data.quality_assessment import (
    QualityPolicy,
    assess_corpus_quality,
    evaluate_tokenizer_readiness,
)
from data.schema import DatasetRecord


class TestPhase14QualityAndTokenizerGate(unittest.TestCase):
    def test_empty_corpus_zero_denominator_and_not_ready(self) -> None:
        rep = assess_corpus_quality([])
        self.assertEqual(rep["status"], "NOT_READY")
        self.assertEqual(rep["rights_cleared_pct"], "NOT_AVAILABLE")
        self.assertEqual(rep["duplicate_rate"], "NOT_AVAILABLE")

        gate = evaluate_tokenizer_readiness([])
        self.assertFalse(gate["ready"])
        self.assertEqual(gate["status"], "NOT_READY")
        self.assertIn("EMPTY_APPROVED_CORPUS", gate["reason_codes"])

    def test_missing_languages_blocks_tokenizer_readiness(self) -> None:
        rec = DatasetRecord(
            record_id="r1",
            source_id="s1",
            source_document="d1",
            language="en",
            domain="banking",
            content_type="faq",
            raw_text="Sample banking text.",
            normalized_text="Sample banking text.",
            quality_status="approved",
            license_status="approved",
            deduplication_hash="abc123",
        )
        gate = evaluate_tokenizer_readiness([rec], QualityPolicy(require_all_languages=True))
        self.assertFalse(gate["ready"])
        self.assertEqual(gate["status"], "BLOCKED")
        self.assertIn("MISSING_REQUIRED_LANGUAGES", gate["reason_codes"])


if __name__ == "__main__":
    unittest.main()

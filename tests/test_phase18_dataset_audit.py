"""Phase 18 dataset audit and duplicate/readiness tests."""

import unittest

from data.dataset_audit import run_dataset_audit
from data.review_workflow import ReviewedSubmission


class TestPhase18DatasetAudit(unittest.TestCase):
    def test_empty_dataset_audit_not_ready(self) -> None:
        rep = run_dataset_audit([])
        self.assertEqual(rep["total_imported_records"], 0)
        self.assertEqual(rep["export_eligible_records"], 0)
        self.assertEqual(rep["readiness"]["corpus"], "CORPUS_NOT_READY")
        self.assertEqual(rep["readiness"]["dataset_export"], "DATASET_EXPORT_NOT_READY")
        self.assertEqual(rep["readiness"]["tokenizer"], "TOKENIZER_NOT_READY")
        self.assertEqual(rep["readiness"]["pretraining"], "PRETRAINING_NOT_READY")

    def test_duplicate_id_and_hash_detection(self) -> None:
        s1 = ReviewedSubmission("id_1", "a1", "en", "banking", "Savings account basics.")
        s2 = ReviewedSubmission("id_1", "a2", "en", "banking", "Savings account basics.")
        rep = run_dataset_audit([s1, s2])
        self.assertEqual(rep["duplicate_record_ids"], 1)
        self.assertEqual(rep["duplicate_hashes"], 1)
        self.assertEqual(rep["export_eligible_records"], 0)


if __name__ == "__main__":
    unittest.main()

"""Phase 15 contributor operations, assignment generator, and readiness tests."""

import unittest
from pathlib import Path

from data.contributor_ops import (
    ContributorOpsEntry,
    build_operational_report,
    generate_topic_assignments,
)
from data.review_workflow import ReviewedSubmission

ROOT = Path(__file__).resolve().parent.parent


class TestPhase15ContributorOps(unittest.TestCase):
    def test_empty_contributor_and_zero_corpus_blocked(self) -> None:
        rep = build_operational_report([], 0, [])
        self.assertEqual(rep["registered_contributors"], 0)
        self.assertEqual(rep["corpus_metrics"]["approved_records"], 0)
        self.assertEqual(rep["readiness"]["corpus_readiness"], "CORPUS_NOT_READY")
        self.assertEqual(rep["readiness"]["tokenizer_readiness"], "TOKENIZER_NOT_READY")
        self.assertEqual(rep["readiness"]["pretraining_readiness"], "PRETRAINING_NOT_READY")

    def test_deterministic_unique_topic_assignments(self) -> None:
        a1 = generate_topic_assignments(ROOT / "configs" / "finance_taxonomy.yaml")
        a2 = generate_topic_assignments(ROOT / "configs" / "finance_taxonomy.yaml")
        self.assertEqual(a1, a2)
        pairs = [(x["topic_id"], x["language"]) for x in a1]
        self.assertEqual(len(pairs), len(set(pairs)))  # no duplicate (topic, lang)

    def test_withdrawal_and_consent_tracking(self) -> None:
        c1 = ContributorOpsEntry("c1", "contacted", "granted", "en", "banking_fundamentals", "assigned", 1, "pending", "active")
        c2 = ContributorOpsEntry("c2", "contacted", "pending", "hi", "", "unassigned", 0, "none", "withdrawn")
        sub = ReviewedSubmission("s1", "c1", "en", "banking_fundamentals", "Savings account basics.")
        rep = build_operational_report([c1, c2], 2, [sub])
        self.assertEqual(rep["consent_complete_contributors"], 1)
        self.assertEqual(rep["withdrawn_contributors"], 1)
        self.assertEqual(rep["readiness"]["corpus_readiness"], "CORPUS_NOT_READY")


if __name__ == "__main__":
    unittest.main()

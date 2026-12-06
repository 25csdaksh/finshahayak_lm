"""Phase 6 corpus operations, revocation, PII screening, and export tests."""

import tempfile
import unittest
from pathlib import Path

from data.corpus_ops import (
    SourceGovernanceError,
    export_approved_corpus,
    revoke_source,
    screen_pii,
    validate_source_entry,
)
from data.ops_cli import main as ops_cli_main
from data.original_content import OriginalContentSubmission, transition_approval_status
from scripts.artifact_hash import verify_sha256_manifest


def _approved_fixture(cid: str = "fix_001") -> OriginalContentSubmission:
    sub = OriginalContentSubmission(
        content_id=cid,
        title="Savings Basics",
        language="en",
        domain="banking",
        content_type="educational_guide",
        author_id="contrib_01",
        authorship_declaration=True,
        rights_declaration=True,
        license_evidence_ref="decl_001",
        created_date="2026-12-04",
        review_date="2026-12-04",
        reviewer_id="rev_01",
        fact_check_status="passed",
        source_citations=["RBI Financial Literacy"],
        body_text="A savings account helps you store money safely and earn interest.",
    )
    sub.sha256_hash = sub.compute_content_hash()
    for st in ("SUBMITTED", "AUTHORSHIP_REVIEW", "RIGHTS_REVIEW", "FACT_CHECK", "LANGUAGE_REVIEW", "APPROVED_FOR_CORPUS"):
        transition_approval_status(sub, st)
    return sub


class TestPhase6CorpusOps(unittest.TestCase):
    def test_source_approval_requires_evidence(self) -> None:
        bad = {"permitted_usage_status": "APPROVED_FOR_CORPUS", "ml_training_permitted": True}
        with self.assertRaises(SourceGovernanceError):
            validate_source_entry(bad)

    def test_revocation_blocks_source(self) -> None:
        reg = {"src_1": {"permitted_usage_status": "APPROVED_FOR_CORPUS", "approved_for_ingestion": True}}
        revoke_source(reg, "src_1", "Rights holder withdrew permission")
        self.assertEqual(reg["src_1"]["permitted_usage_status"], "REVOKED")
        self.assertFalse(reg["src_1"]["approved_for_ingestion"])

    def test_pii_screening_detects_phone_and_pan(self) -> None:
        self.assertTrue(screen_pii("Call +91 9876543210 for details")["pii_detected"])
        self.assertTrue(screen_pii("PAN is ABCDE1234F")["pii_detected"])
        self.assertFalse(screen_pii("UPI PIN should never be shared.")["pii_detected"])

    def test_empty_corpus_export_blocked_and_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            res = export_approved_corpus([], set(), Path(tmpdir))
            self.assertFalse(res["exported"])
            self.assertEqual(res["status"], "BLOCKED_ZERO_ELIGIBLE_RECORDS")
        self.assertEqual(ops_cli_main(["check-sources"]), 0)
        self.assertEqual(ops_cli_main(["export-corpus"]), 1)

    def test_approved_export_with_revocation_and_manifest(self) -> None:
        s1 = _approved_fixture("fix_keep")
        s2 = _approved_fixture("fix_revoked")
        with tempfile.TemporaryDirectory() as tmpdir:
            res = export_approved_corpus([s1, s2], {"fix_revoked"}, Path(tmpdir), seed=42)
            self.assertTrue(res["exported"])
            self.assertEqual(res["approved_records"], 1)
            ver = verify_sha256_manifest(Path(res["export_path"]))
            self.assertTrue(ver["valid"])


if __name__ == "__main__":
    unittest.main()

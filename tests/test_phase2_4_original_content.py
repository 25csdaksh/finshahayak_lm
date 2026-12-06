"""Phase 2.4 tests for original content intake, rights gate, and reporting."""

import tempfile
import unittest
from pathlib import Path

from data.original_content import (
    IntakeValidationError,
    OriginalContentSubmission,
    integrate_approved_submissions,
    transition_approval_status,
    validate_submission_schema,
)
from scripts.generate_phase2_4_reports import generate_phase2_4_reports


def _make_valid_submission(content_id: str = "orig_001", lang: str = "en", text: str = "") -> OriginalContentSubmission:
    body = text or "Understanding UPI PIN safety: never share your PIN or OTP with anyone."
    sub = OriginalContentSubmission(
        content_id=content_id,
        title="UPI Safety Basics",
        language=lang,
        domain="upi_safety",
        content_type="educational_guide",
        author_id="author_01",
        authorship_declaration=True,
        rights_declaration=True,
        license_evidence_ref="rights_decl_001",
        created_date="2026-12-04",
        review_date="2026-12-04",
        reviewer_id="rev_01",
        fact_check_status="passed",
        source_citations=["NPCI UPI Safety Guidelines"],
        body_text=body,
    )
    sub.sha256_hash = sub.compute_content_hash()
    return sub


def _advance_to_approved(sub: OriginalContentSubmission) -> None:
    for state in (
        "SUBMITTED",
        "AUTHORSHIP_REVIEW",
        "RIGHTS_REVIEW",
        "FACT_CHECK",
        "LANGUAGE_REVIEW",
        "APPROVED_FOR_CORPUS",
    ):
        transition_approval_status(sub, state)


class TestPhase24OriginalContent(unittest.TestCase):
    def test_empty_corpus_behavior(self) -> None:
        records, audit = integrate_approved_submissions([])
        self.assertEqual(records, [])
        self.assertEqual(audit["approved_records"], 0)

    def test_invalid_lifecycle_transition_blocked(self) -> None:
        sub = _make_valid_submission()
        with self.assertRaises(IntakeValidationError):
            transition_approval_status(sub, "APPROVED_FOR_CORPUS")  # cannot skip states

    def test_missing_rights_evidence_blocks_approval(self) -> None:
        sub = _make_valid_submission()
        sub.rights_declaration = False
        for state in ("SUBMITTED", "AUTHORSHIP_REVIEW", "RIGHTS_REVIEW", "FACT_CHECK", "LANGUAGE_REVIEW"):
            transition_approval_status(sub, state)
        with self.assertRaises(IntakeValidationError):
            transition_approval_status(sub, "APPROVED_FOR_CORPUS")

    def test_pii_blocks_approval(self) -> None:
        sub = _make_valid_submission(text="My PAN is ABCDE1234F and this should not be approved.")
        for state in ("SUBMITTED", "AUTHORSHIP_REVIEW", "RIGHTS_REVIEW", "FACT_CHECK", "LANGUAGE_REVIEW"):
            transition_approval_status(sub, state)
        with self.assertRaises(IntakeValidationError):
            transition_approval_status(sub, "APPROVED_FOR_CORPUS")

    def test_approved_only_ingestion_and_hash_integrity(self) -> None:
        s1 = _make_valid_submission("orig_en", "en")
        _advance_to_approved(s1)
        s2 = _make_valid_submission("orig_draft", "hi", "बचत खाते में ब्याज दर।")  # stays DRAFT
        records, audit = integrate_approved_submissions([s1, s2], seed=42)
        self.assertEqual(audit["approved_records"], 1)
        self.assertEqual(records[0].record_id, "orig_en")

        # Tampered hash must fail
        s1.sha256_hash = "0" * 64
        with self.assertRaises(IntakeValidationError):
            integrate_approved_submissions([s1], seed=42)

    def test_multilingual_unicode_and_report_generation(self) -> None:
        s_gu = _make_valid_submission("orig_gu", "gu", "UPI દ્વારા ₹500 ની ચુકવણી સુરક્ષિત રીતે કરો.")
        _advance_to_approved(s_gu)
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            res = generate_phase2_4_reports([s_gu], out_reports_dir=tmp / "reports", out_docs_dir=tmp / "docs")
            self.assertEqual(res["approved_corpus_records"], 1)
            self.assertTrue((tmp / "docs" / "phase-02.4-original-corpus-framework-report.md").is_file())
            self.assertTrue((tmp / "reports" / "phase-02.4-framework-audit.json").is_file())


if __name__ == "__main__":
    unittest.main()

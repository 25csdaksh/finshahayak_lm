"""Phase 2.5 tests for human authoring operations, assignments, and readiness."""

import tempfile
import unittest
from pathlib import Path

from data.authoring_ops import (
    AuthoringOpsError,
    ContributorRecord,
    assess_readiness,
    build_coverage_matrix,
    load_assignments,
)
from scripts.generate_phase2_5_reports import generate_phase2_5_reports

ROOT = Path(__file__).resolve().parent.parent


class TestPhase25AuthoringOps(unittest.TestCase):
    def test_contributor_rights_declaration_required(self) -> None:
        c = ContributorRecord("contrib_01", True, False, "2026-12-04")
        with self.assertRaises(AuthoringOpsError):
            c.validate()

        c_ok = ContributorRecord("contrib_01", True, True, "2026-12-04")
        c_ok.validate()

    def test_assignment_catalog_valid(self) -> None:
        assignments = load_assignments(ROOT / "configs" / "authoring_assignments.yaml")
        self.assertGreaterEqual(len(assignments), 3)
        langs = {a["language"] for a in assignments}
        self.assertEqual(langs, {"en", "hi", "gu"})

    def test_empty_pilot_readiness_and_coverage(self) -> None:
        assignments = load_assignments(ROOT / "configs" / "authoring_assignments.yaml")
        cov = build_coverage_matrix(assignments, [])
        self.assertEqual(cov["actual_submissions_count"], 0)
        readiness = assess_readiness([])
        self.assertFalse(readiness["ready_for_tokenizer_experimentation"])
        self.assertFalse(readiness["ready_for_pretraining"])

    def test_deterministic_report_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            r1 = generate_phase2_5_reports(
                ROOT / "configs" / "authoring_assignments.yaml",
                submissions=[],
                out_reports_dir=tmp / "r1",
                out_docs_dir=tmp / "d1",
            )
            self.assertEqual(r1["approved_records"], 0)
            self.assertTrue((tmp / "d1" / "phase-02.5-human-authoring-pilot-report.md").is_file())
            self.assertTrue((tmp / "r1" / "phase-02.5-readiness-assessment.json").is_file())


if __name__ == "__main__":
    unittest.main()

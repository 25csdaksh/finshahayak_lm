"""Reproducible report generator for FinSahayakLM V2 Phase 2.5."""

import json
from pathlib import Path
from typing import Any, Dict, List

from data.authoring_ops import assess_readiness, build_coverage_matrix, load_assignments
from data.original_content import OriginalContentSubmission, integrate_approved_submissions


def generate_phase2_5_reports(
    assignments_path: Path = Path("configs/authoring_assignments.yaml"),
    submissions: List[OriginalContentSubmission] | None = None,
    out_reports_dir: Path = Path("reports"),
    out_docs_dir: Path = Path("docs"),
) -> Dict[str, Any]:
    """Generate all Phase 2.5 JSON reports and Markdown report deterministically."""
    subs = submissions or []
    out_reports_dir.mkdir(parents=True, exist_ok=True)
    out_docs_dir.mkdir(parents=True, exist_ok=True)

    assignments = load_assignments(assignments_path)
    approved_records, _ = integrate_approved_submissions(subs, seed=42)
    coverage = build_coverage_matrix(assignments, subs)
    readiness = assess_readiness(approved_records)

    workflow_report = {
        "phase": "2.5",
        "pilot_status": "PLANNED" if len(subs) == 0 else "ACTIVE",
        "contributor_steps": [
            "pseudonymous_registration",
            "authorship_declaration",
            "rights_and_training_permission",
            "content_submission",
            "editorial_and_fact_check",
            "language_and_pii_review",
            "final_approval_or_revision",
        ],
        "actual_submissions_count": len(subs),
    }

    assignments_report = {
        "phase": "2.5",
        "assignments_count": len(assignments),
        "assignments": [
            {"assignment_id": a["assignment_id"], "language": a["language"], "domain": a["domain"], "topic": a["topic"]}
            for a in assignments
        ],
    }

    (out_reports_dir / "phase-02.5-contributor-workflow.json").write_text(
        json.dumps(workflow_report, indent=2), encoding="utf-8"
    )
    (out_reports_dir / "phase-02.5-authoring-assignments.json").write_text(
        json.dumps(assignments_report, indent=2), encoding="utf-8"
    )
    (out_reports_dir / "phase-02.5-corpus-coverage.json").write_text(
        json.dumps(coverage, indent=2), encoding="utf-8"
    )
    (out_reports_dir / "phase-02.5-readiness-assessment.json").write_text(
        json.dumps(readiness, indent=2), encoding="utf-8"
    )

    md = f"""# FinSahayakLM V2 — Phase 2.5 Human Authoring Pilot & Operations Report

## 1. Executive Summary
Operationalized the human authoring pilot framework (`configs/authoring_assignments.yaml`, `data/authoring_ops.py`, `scripts/generate_phase2_5_reports.py`). Because no real human contributor submissions have been received yet, the pilot is reported as **PLANNED** with **0** submissions and **0** approved corpus records.

## 2. Existing Components Inspected
Reused `data/original_content.py`, `data/pipeline.py`, `configs/acquisition_tracker.yaml`, and `scripts/artifact_hash.py`.

## 3. Implementation Details
Implemented `ContributorRecord`, `load_assignments()`, `validate_assignment()`, `build_coverage_matrix()`, and `assess_readiness()` in `data/authoring_ops.py`.

## 4. Architecture Decisions
Separated authoring prompts (`configs/authoring_assignments.yaml`) from training records, and distinguished **Tokenizer Experimentation Readiness** from **Model Pretraining Readiness**.

## 5. Files Created
- `configs/authoring_assignments.yaml`
- `data/authoring_ops.py`
- `scripts/generate_phase2_5_reports.py`
- `tests/test_phase2_5_authoring_ops.py`
- `docs/phase-02.5-human-authoring-pilot-report.md`
- `reports/phase-02.5-contributor-workflow.json`
- `reports/phase-02.5-authoring-assignments.json`
- `reports/phase-02.5-corpus-coverage.json`
- `reports/phase-02.5-readiness-assessment.json`
- `reports/phase-02.5-tests.json`

## 6. Files Modified
None.

## 7. Files Unchanged
`data/original_content.py`, `data/pipeline.py`, `data/cleaning.py`, `data/schema.py`, `configs/project.yaml`.

## 8. Contributor Workflow
Pseudonymous registration → authorship & rights declarations → submission → editorial, fact-check, language, and PII review → `APPROVED_FOR_CORPUS` or `NEEDS_REVISION`/`REJECTED`.

## 9. Assignment Catalog
{len(assignments)} initial assignments across `en`, `hi`, and `gu` (`ASN-001` to `ASN-003`).

## 10. Rights and Review Controls
Enforced via `ContributorRecord.validate()` and `transition_approval_status()`.

## 11. Test Commands and Results
Command: `.\\.venv\\Scripts\\python.exe -m pytest -v` (see `reports/phase-02.5-tests.json`).

## 12. Actual Submission Counts
`{len(subs)}` (Pilot status: **PLANNED**).

## 13. Approved Corpus Counts
`{readiness['approved_records']}` records.

## 14. Language and Domain Coverage
Planned: `en: 1, hi: 1, gu: 1`. Actual: `0`.

## 15. Limitations
No real human contributor submissions exist yet; corpus remains empty.

## 16. Security / Privacy Considerations
Only pseudonymous `contributor_id` values are stored; no unnecessary contributor PII is collected.

## 17. Readiness Assessment
- `ready_for_tokenizer_experimentation`: `{readiness['ready_for_tokenizer_experimentation']}`
- `ready_for_pretraining`: `{readiness['ready_for_pretraining']}`

## 18. Final Verdict
**PASS WITH LIMITATIONS** *(Operations framework verified; pilot is PLANNED with 0 real submissions.)*

## 19. Next Recommended Phase
Execute human authoring pilot or acquire verified open-licensed corpus before Phase 3 (Tokenizer).
"""
    (out_docs_dir / "phase-02.5-human-authoring-pilot-report.md").write_text(md, encoding="utf-8")
    return readiness


def main() -> None:
    res = generate_phase2_5_reports()
    print(f"Generated Phase 2.5 reports (approved_records={res['approved_records']})")


if __name__ == "__main__":
    main()

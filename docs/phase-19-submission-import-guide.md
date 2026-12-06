# FinSahayakLM V2 — Phase 19 Submission Import Guide
Use `import_submission_payload()` (`data/intake.py`) followed by `ReviewedSubmission` (`data/review_workflow.py`) and `evaluate_submission_acceptance()` (`data/acceptance_gate.py`). Imported records always enter as `SUBMITTED` and never auto-approve.

# FinSahayakLM V2 — Phase 23 Owner Authoring Guide
1. Use [phase-23-finance-content-template.md](file:///c:/soni/finshahayak_lm/docs/phase-23-finance-content-template.md) to author original educational explanations.
2. Any AI-assisted draft must be labeled `AI_ASSISTED_DRAFT` and remain `DRAFT` until human-reviewed, fact-checked, and rights-cleared.
3. Import via `import_submission_payload()` (`data/intake.py`) and route through `ReviewedSubmission` (`data/review_workflow.py`) — owner-authored content is never auto-approved.

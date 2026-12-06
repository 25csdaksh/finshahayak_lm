# FinSahayakLM V2 — Phase 25 Corpus Onboarding Guide
To promote any `DRAFT` into the production corpus:
1. Human edits & verifies factual accuracy.
2. Owner/contributor signs `authorship_declaration` and `rights_declaration`.
3. Import via `import_submission_payload()` (`data/intake.py`).
4. Complete `CONTENT_REVIEW_PENDING` → `COMPLIANCE_REVIEW_PENDING` → `APPROVED` (`data/review_workflow.py`).
5. Export via `export_approved_corpus()` (`data/corpus_ops.py`).

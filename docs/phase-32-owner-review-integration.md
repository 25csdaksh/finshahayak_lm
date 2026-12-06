# FinSahayakLM V2 — Phase 32 Owner Review Integration
Implemented [review_adapter.py](file:///c:/soni/finshahayak_lm/data/review_adapter.py) (`adapt_owner_review_record`, `load_and_adapt_jsonl`) connecting `reports/owner_reviews.jsonl` to `ReviewedSubmission` (`data/review_workflow.py`) and `evaluate_submission_acceptance()` (`data/acceptance_gate.py`).
- Never mutates `reports/owner_reviews.jsonl`.
- Fails closed on malformed JSONL, missing `reviewer_id`, duplicate `record_id`, or unsupported decisions.
- `DRAFT-001` (`NEEDS_MORE_EVIDENCE`, `PENDING_OWNER_REVIEW`) evaluates to `PENDING_REVIEW` (`export_eligible: false`).

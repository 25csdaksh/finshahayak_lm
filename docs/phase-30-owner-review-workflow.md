# FinSahayakLM V2 — Phase 30 Owner Review Workflow
Implemented in [owner_review_cli.py](file:///c:/soni/finshahayak_lm/data/owner_review_cli.py):
- `create_owner_review_record()` enforces `reviewer_id`, `claim_status` (`verified`, `incorrect`, `needs_further_verification`, `not_applicable`), `decision` (`NEEDS_CORRECTION`, `NEEDS_MORE_EVIDENCE`, `REJECTED`, `REVIEW_COMPLETE_PENDING_RIGHTS`, `REVIEW_COMPLETE_PENDING_QUALITY_GATE`), required `evidence_ref` when `verified`, duplicate prevention, and `production_approved = False`.

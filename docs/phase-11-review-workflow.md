# FinSahayakLM V2 — Phase 11 Review Workflow
Implemented in [review_workflow.py](file:///c:/soni/finshahayak_lm/data/review_workflow.py):
- States: `SUBMITTED`, `CONTENT_REVIEW_PENDING`, `CONTENT_REJECTED`, `COMPLIANCE_REVIEW_PENDING`, `COMPLIANCE_REJECTED`, `APPROVED`, `REVOKED`.
- Enforces explicit `reviewer_id`, `timestamp_utc`, rejection/revocation `reason`, no self-approval (`reviewer_id != author_id`), immutable `audit_events`, and `revision_history` preservation on `resubmit()`.

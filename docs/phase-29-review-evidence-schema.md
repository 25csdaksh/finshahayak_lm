# FinSahayakLM V2 — Phase 29 Review Evidence Schema
Every genuine human review decision must include:
- `reviewer_id` (authorized reviewer)
- `review_timestamp_utc`
- `record_id` & `reviewed_sha256_hash`
- `review_outcome` (`APPROVED`, `CONTENT_REJECTED`, `COMPLIANCE_REJECTED`, `NEEDS_REVISION`)
- `fact_check_status`, `language_review_status`, `rights_status`
- `evidence_or_rationale` & `corrections_required`

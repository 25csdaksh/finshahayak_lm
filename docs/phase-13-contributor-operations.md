# FinSahayakLM V2 — Phase 13 Repeatable Contributor Operations Workflow

1. **Recruit Contributor** (outreach material in `docs/phase-13-outreach-material.md`)
2. **Explain Purpose & Usage** (`docs/contributor-onboarding-package.md`)
3. **Obtain Explicit Consent** (`configs/contributor_tracker.yaml`)
4. **Assign Finance Topic** (`configs/authoring_assignments.yaml`)
5. **Receive Original Content** (`data/intake.py:import_submission_payload`)
6. **Validate Submission** (schema, SHA-256, PII screening, deduplication)
7. **Perform Content Review** (`data/review_workflow.py` — `CONTENT_REVIEW_PENDING`)
8. **Perform Compliance Review** (`COMPLIANCE_REVIEW_PENDING`)
9. **Approve or Reject** (`APPROVED` / `CONTENT_REJECTED` / `COMPLIANCE_REJECTED`)
10. **Check Export Eligibility** (`is_export_eligible()`, `verify_training_readiness_gate()`)
11. **Record Audit Trail** (`audit_events` + `revision_history`)
12. **Process Withdrawal / Revocation** (`REVOKED` + `is_export_manifest_stale()`)

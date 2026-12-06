# FinSahayakLM V2 — Phase 16 Human Review Procedure
1. Recruit genuine contributors outside the software.
2. Obtain explicit consent (`configs/contributor_tracker.yaml`).
3. Assign topic & language (`generate_topic_assignments()`).
4. Validate intake (`data/intake.py`).
5. Perform independent content review (`CONTENT_REVIEW_PENDING` → `COMPLIANCE_REVIEW_PENDING`).
6. Perform compliance review (`APPROVED` or `COMPLIANCE_REJECTED`).
7. Recompute quality report, readiness gate, and export eligible records (`export_approved_corpus()`).

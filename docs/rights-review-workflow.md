# FinSahayakLM V2 — Rights Review Workflow

1. **Discovery**: Register candidate source in `SourceEntry` with `verification_status="discovered"`.
2. **Evidence Capture**: Attach `RightsEvidence` (`evidence_ref`, `rights_status`, `expiration_date`, per-use flags).
3. **Human Verification**: A human reviewer verifies license terms and sets `human_verified=True` and `reviewer_id`.
4. **Per-Use Gate**: `evaluate_per_use_eligibility()` evaluates `model_training`, `retrieval_rag`, `redistribution`, and `commercial_deployment` independently, failing closed on `UNKNOWN`, `PERMISSION_PENDING`, `RESTRICTED`, `REJECTED`, or `EXPIRED`.

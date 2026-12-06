# FinSahayakLM V2 — Phase 30 Owner Review Guide
1. List drafts: `.\.venv\Scripts\python.exe -m data.owner_review_cli list`
2. Inspect `DRAFT-001`: `.\.venv\Scripts\python.exe -m data.owner_review_cli inspect --id DRAFT-001`
3. Personally verify factual claims against official RBI/SEBI/NPCI/IRDAI sources.
4. Record your review decision using `create_owner_review_record()` with your `reviewer_id` and `evidence_ref`.
5. Production approval remains gated by `evaluate_submission_acceptance()` (`data/acceptance_gate.py`).

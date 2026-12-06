# FinSahayakLM V2 — Phase 17 Submission Evidence Specification
Each genuine submission generates a privacy-safe evidence record containing:
- `submission_id`, pseudonymous `contributor_id`, `content_hash` (SHA-256)
- `language` (`en`/`hi`/`gu`), `topic` (from `finance_taxonomy.yaml`)
- `rights_declaration_status`, `consent_status`, `pii_screening_result`
- `quality_rubric_scores` (`evaluate_content_rubric()`)
- `content_reviewer_decision`, `compliance_reviewer_decision`, `revision_history`, `export_eligibility`

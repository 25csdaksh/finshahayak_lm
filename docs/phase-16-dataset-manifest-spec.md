# FinSahayakLM V2 — Phase 16 Dataset Manifest Specification
- Eligible exports include `record_id`, `source_id`, `language`, `domain`, `version`, `sha256_hash`, `approval_status`, `license_status`, `pii_cleared`, and `timestamp_utc`.
- No unnecessary contributor PII is included.
- Revocation invalidates stale manifests (`is_export_manifest_stale()`).

# FinSahayakLM V2 — Dataset Record Schema

Every record processed by the FinSahayakLM V2 data pipeline conforms to the following structured schema. Raw source material is kept immutable; normalized outputs and exclusion reasons are written to separate artifacts.

| Field | Type | Description |
| :--- | :--- | :--- |
| `record_id` | `str` | Unique identifier for the record. |
| `source_id` | `str` | Identifier referencing `configs/source_registry.yaml`. |
| `source_document` | `str` | Document/file identifier used for document-level split grouping (prevents leakage). |
| `language` | `str` | ISO 639-1 code (`en`, `hi`, `gu`). |
| `domain` | `str` | Financial domain category (e.g., `banking`, `upi_safety`, `loans_credit`, `insurance`, `taxation`, `savings_budgeting`, `investments`, `fraud_awareness`). |
| `content_type` | `str` | Format/type (e.g., `educational_guide`, `faq`, `glossary`, `circular_summary`). |
| `raw_text` | `str` | Immutable original text as ingested. |
| `normalized_text` | `str` | Conservatively cleaned text (NFC Unicode, HTML stripped, whitespace normalized). |
| `quality_status` | `str` | `approved` or `excluded`. |
| `license_status` | `str` | `approved`, `unverified`, or `restricted`. |
| `deduplication_hash` | `str` | SHA-256 hex digest of `normalized_text` for exact/normalized deduplication. |
| `split` | `str` | Assigned split: `train`, `val`, `test`, or `excluded`. |
| `exclusion_reason` | `str \| null` | Auditable reason if `quality_status == "excluded"` (e.g., `empty_or_too_short`, `pii_detected`, `duplicate`, `unverified_license`, `corrupted_encoding`). |

# FinSahayakLM V2 — Corpus Expansion Plan (Phases 221–230)

- **Target Languages**: English (`en`), Hindi (`hi`), Gujarati (`gu`).
- **Source Categories**: Official public educational material (with explicit ML training permission), explicitly licensed datasets, original human-authored educational examples, and permission-based content.
- **Ingestion Pipeline**: Preserves original source, computes SHA-256 content hashes, validates UTF-8/NFC & script adherence (`check_language_adherence`), screens PII (`screen_pii`), and keeps unverified/AI-assisted records out of eligible exports.

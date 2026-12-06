# FinSahayakLM V2 — Provenance Requirements

- `PROJECT_OWNED` is a declaration, not proof. Every record requires a non-empty `evidence_ref` (e.g., internal authoring log or verified license reference) before `rights_provenance` can pass.
- Original records in `data/staging_pilot_corpus.jsonl` are never overwritten; review actions are appended to `reports/pilot_owner_reviews.jsonl`.

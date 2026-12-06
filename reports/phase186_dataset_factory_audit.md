# FinSahayakLM V2 — Phase 186 Dataset Factory Audit

- **Existing Capabilities**:
  - `data/original_factory.py`: `OriginalContentRecord`, `compute_record_hash`, `submit_human_review`, `export_approved_records`, `compute_dataset_statistics`.
  - `data/source_registry.py`: `SourceEntry`, `RightsEvidence`, `evaluate_per_use_eligibility`.
  - `data/owner_review_cli.py`: CLI for owner review (`list`, `inspect`, `create-review`).
  - `training/smoke_gate.py`: `check_smoke_training_gate`.
- **Current Record Counts**:
  - Approved production records: `0`
  - Staging drafts: `10` (`AI_ASSISTED_DRAFT`)
  - Eligible tokens: `0`
- **Owner Actions Required**:
  - Author original educational records (EN/HI/GU) or obtain written permissions for external sources, then run `.\.venv\Scripts\python.exe .\data\owner_review_cli.py list` and `create-review`.

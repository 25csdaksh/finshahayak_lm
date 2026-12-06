# FinSahayakLM V2 — Phase 231–240 Corpus Status Report

- **Implemented**: Added `progress-dashboard` (`compute_review_dashboard`) to `data/pilot_review_cli.py`, computing counts dynamically from `data/staging_pilot_corpus.jsonl` and `reports/pilot_owner_reviews.jsonl`.
- **Actual Metrics**:
  - Total pilot staging records: `14` (`6` EN, `4` HI, `4` GU) + `10` earlier staging drafts
  - Eligible / Approved records: `0`
  - Tokenizer qualification: **Cannot proceed** (`TOKENIZER_NOT_READY`)
- **Tests**: `.\.venv\Scripts\python.exe -m pytest -v` -> **139 passed, 0 failed, 0 skipped** in `8.52s`.

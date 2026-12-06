# FinSahayakLM V2 — Phase 20 Import CLI Guide
- `.\.venv\Scripts\python.exe -m data.ops_cli check-sources`
- `.\.venv\Scripts\python.exe -m data.ops_cli export-corpus` (fails closed when 0 eligible records exist)
- `.\.venv\Scripts\python.exe -m training.cli check-readiness` (reports `TRAINING_BLOCKED_NO_APPROVED_CORPUS`)

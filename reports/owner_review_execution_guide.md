# FinSahayakLM V2 — Owner Review Execution Guide

Use `data/pilot_review_cli.py` to review the 14 pilot records in `data/staging_pilot_corpus.jsonl` without modifying the original JSONL:

- **List all 14 records and blockers**:
  ```powershell
  .\.venv\Scripts\python.exe -m data.pilot_review_cli review-list
  ```
- **Inspect a specific record**:
  ```powershell
  .\.venv\Scripts\python.exe -m data.pilot_review_cli review-detail --record-id PILOT-EN-001
  ```
- **Submit a human review decision**:
  ```powershell
  .\.venv\Scripts\python.exe -m data.pilot_review_cli submit-review --record-id PILOT-EN-001 --reviewer-id owner_1 --decision REVIEW_COMPLETE_PENDING_RIGHTS --evidence-ref "internal://author-log-001" --notes "Verified educational explanation"
  ```

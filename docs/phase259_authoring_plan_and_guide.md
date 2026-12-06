# FinSahayakLM V2 — Phase 259: Dataset Authoring Plan & Guide

## 1. Pilot Target (100 Original Records)
- **English**: `34` records
- **Hindi**: `33` records
- **Gujarati**: `33` records
- **Topics**: Financial literacy fundamentals, Saving and budgeting, Banking and UPI safety, Simple and compound interest, Loans and credit, Insurance basics, Investments and risk, Indian financial terminology.

## 2. Provenance & Status Distinction
- **Human-authored original content**: `review_status="DRAFT"`, `author_attribution="<author_id>"`.
- **AI-assisted drafts**: `review_status="AI_ASSISTED_DRAFT"` (never auto-approved).
- **Licensed/source-derived content**: Requires `TrustedRightsRegistry` verification (`TRAINING_ALLOWED`, `human_verified=True`).

## 3. CLI Commands
```powershell
.\.venv\Scripts\python.exe -m data.authoring_studio stats --corpus data/staging_pilot_corpus.jsonl
.\.venv\Scripts\python.exe -m data.authoring_studio list --language gu
.\.venv\Scripts\python.exe -m data.pilot_review_cli submit-review --record-id PILOT-EN-001 --reviewer-id owner_1 --decision REVIEW_COMPLETE_PENDING_RIGHTS
```

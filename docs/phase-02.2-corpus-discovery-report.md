# FinSahayakLM V2 — Phase 2.2 Corpus Discovery & Licensing Report

## 1. Executive Summary
Conducted open-licensed multilingual finance dataset discovery across Hugging Face and `data.gov.in`. Evaluated **6** candidate datasets against the 5-state licensing gate (`APPROVED_FOR_TRAINING`, `APPROVED_WITH_ATTRIBUTION`, `LEGAL_REVIEW_REQUIRED`, `RESTRICTED`, `REJECTED`). **0** datasets passed for immediate ingestion without legal/provenance ambiguity; therefore, **0 records** were acquired.

## 2. Candidate Datasets & Licensing Gate
- `rohith2006345/finlit-india-complete-dataset` (EN/HI, `MIT`) → `LEGAL_REVIEW_REQUIRED` (software license on text data; provenance unverified).
- `NPCI/nemo-gym-indian-banking` (EN, `Apache-2.0`) → `LEGAL_REVIEW_REQUIRED` (synthetic tool-use gym environment, not educational prose).
- `bharatgenai/BhashaBench-Finance` (EN/HI, `Apache-2.0`) → `LEGAL_REVIEW_REQUIRED` (evaluation benchmark; contamination & exam copyright risk).
- `bharatgenai/BhashaBench-Multi` (EN/HI/GU, `Apache-2.0`) → `LEGAL_REVIEW_REQUIRED` (translated evaluation benchmark).
- `Rajveer-code/IndiaFinBench` (EN, `CC-BY-4.0`) → `LEGAL_REVIEW_REQUIRED` (evaluation benchmark; underlying regulatory text rights).
- `data.gov.in` (`GODL-India`) → `REJECTED` (permissive license, but tabular statistical CSVs rather than natural-language prose).

## 3. Test Results
- `.\.venv\Scripts\python.exe -m pytest -v`: **25 passed, 0 failed, 0 skipped**.

## 4. Final Verdict
**PASS WITH LIMITATIONS — DISCOVERY COMPLETE, CORPUS INSUFFICIENT**

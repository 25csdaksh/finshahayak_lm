# FinSahayakLM V2 — Phase 2.1 Source Verification & Licensing Report

## 1. Executive Summary
Audited the 4 candidate Indian financial education sources (RBI, SEBI, NPCI, IRDAI) against their official copyright and terms-of-use policies. **None** of the 4 sources currently grant explicit permission for ML model training or bulk redistribution. Per Phase 2.1 stop conditions, **0 records were ingested** and the corpus count is preserved at `0`. All **24/24** tests pass.

## 2. Source-by-Source Licensing Audit
1. **RBI (`rbi_fin_edu_public`)**: `LEGAL_REVIEW_REQUIRED` (`approved_for_ingestion: false`). Official policy states *"All Rights Reserved"* to RBI; no ML training grant.
2. **SEBI (`sebi_investor_edu`)**: `LEGAL_REVIEW_REQUIRED` (`approved_for_ingestion: false`). Reproduction is permitted *"free of charge after obtaining proper permission"* via mail; cannot ingest without written authorization.
3. **NPCI (`npci_upi_safety`)**: `RESTRICTED` (`approved_for_ingestion: false`). Footer states *"All rights reserved"* and restricts unauthorized copying/reproduction/distribution.
4. **IRDAI (`irdai_policyholder_edu`)**: `LEGAL_REVIEW_REQUIRED` (`approved_for_ingestion: false`). Standard GoI-style reproduction with attribution, but ML model training / derivative weights are not explicitly addressed.

## 3. Corpus Readiness & Next Steps
- **Approved Corpus**: `0` records (`en: 0, hi: 0, gu: 0`).
- **Ready for Tokenizer Experimentation?**: **No.** Further licensed corpus acquisition is required.
- **Recommended Next Steps**:
  1. Request written educational/research ML training permission from SEBI/RBI/NPCI/IRDAI, **or**
  2. Ingest explicitly open-licensed (CC-BY / CC0 / MIT / Apache-2.0) multilingual financial/educational datasets (e.g., Wikimedia/CC-BY-SA financial literacy articles, open government datasets under NDSAP/Open Government Data License India with explicit ML-compatible terms).

## 4. Test Results
- `.\.venv\Scripts\python.exe -m pytest -v`: **24 passed, 0 failed, 0 skipped** in `5.89s`.

## 5. Final Verdict
**PASS WITH LIMITATIONS — PIPELINE VERIFIED, CORPUS INSUFFICIENT**

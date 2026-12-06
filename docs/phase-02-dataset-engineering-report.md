# FinSahayakLM V2 — Phase 2 Dataset Engineering & Governance Report

## 1. Executive Summary
Phase 2 established the reproducible, auditable dataset engineering pipeline for **FinSahayakLM V2** (`data/schema.py`, `data/cleaning.py`, `data/pipeline.py`), documented the dataset record schema ([dataset-schema.md](file:///c:/soni/finshahayak_lm/docs/dataset-schema.md)), and created the source provenance registry ([source_registry.yaml](file:///c:/soni/finshahayak_lm/configs/source_registry.yaml)). All **22/22** unit, integration, and hardware tests pass.

## 2. Files Created / Modified
- [dataset-schema.md](file:///c:/soni/finshahayak_lm/docs/dataset-schema.md)
- [source_registry.yaml](file:///c:/soni/finshahayak_lm/configs/source_registry.yaml)
- [data/__init__.py](file:///c:/soni/finshahayak_lm/data/__init__.py)
- [data/schema.py](file:///c:/soni/finshahayak_lm/data/schema.py)
- [data/cleaning.py](file:///c:/soni/finshahayak_lm/data/cleaning.py)
- [data/pipeline.py](file:///c:/soni/finshahayak_lm/data/pipeline.py)
- [tests/test_dataset_pipeline.py](file:///c:/soni/finshahayak_lm/tests/test_dataset_pipeline.py)
- [phase-02-source-registry.json](file:///c:/soni/finshahayak_lm/reports/phase-02-source-registry.json)
- [phase-02-dataset-audit.json](file:///c:/soni/finshahayak_lm/reports/phase-02-dataset-audit.json)
- [phase-02-language-distribution.json](file:///c:/soni/finshahayak_lm/reports/phase-02-language-distribution.json)
- [phase-02-split-audit.json](file:///c:/soni/finshahayak_lm/reports/phase-02-split-audit.json)
- [phase-02-tests.json](file:///c:/soni/finshahayak_lm/reports/phase-02-tests.json)

## 3. Dataset Source & Licensing Summary
- 4 candidate official Indian financial education sources (RBI, SEBI, NPCI, IRDAI) are registered in [source_registry.yaml](file:///c:/soni/finshahayak_lm/configs/source_registry.yaml).
- All 4 are currently marked `UNVERIFIED` (`approved_for_ingestion: false`) until their redistribution and ML-training terms are explicitly audited.

## 4. Dataset Counts & Language Distribution
- **Live Corpus Records**: `0` (no unverified external data ingested; no synthetic data fabricated).
- **Pipeline Verification**: Tested on controlled EN/HI/GU fixtures in [test_dataset_pipeline.py](file:///c:/soni/finshahayak_lm/tests/test_dataset_pipeline.py).

## 5. Cleaning, Deduplication & Split Methodology
- **Cleaning**: Conservative HTML stripping, NFC-only Unicode normalization (preserving Gujarati `U+0A80–U+0AFF`, Devanagari `U+0900–U+097F`, `₹`, and financial numbers), PII detection (PAN, Aadhaar-like 12-digit, email), and auditable `exclusion_reason` logging.
- **Deduplication**: Exact SHA-256 hashing of `normalized_text` (`deduplication_hash`).
- **Splitting**: Document-level grouped deterministic splitting (`seed=42`) ensuring `cross_split_document_overlap == 0`.

## 6. Test Results
- Command: `.\.venv\Scripts\python.exe -m pytest -v`
- Result: **22 passed, 0 failed, 0 skipped** in `6.24s` (16 existing Phase 0/0.1/1 tests + 6 new Phase 2 tests).

## 7. Known Limitations
- External financial education sources remain `UNVERIFIED` and un-ingested pending license/provenance verification.

## 8. Final Verdict
**PASS WITH LIMITATIONS**

*(Data engineering pipeline, schema, cleaning, deduplication, leakage-free splitting, and 22/22 tests are verified; live corpus ingestion awaits verified source licensing.)*

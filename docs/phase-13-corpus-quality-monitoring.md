# FinSahayakLM V2 — Phase 13 Corpus Quality Monitoring

## 1. Monitored Metrics & Formulas
- **Rejection Rate**: `rejected_records / total_submissions` (reported as `null` / `N/A` when `total_submissions == 0` to avoid division-by-zero or misleading averages).
- **Rights / PII / Fact-Check Completion**: `cleared_records / total_submissions` (`N/A` when `0`).
- **Coverage Gaps**: All 15 taxonomy categories across `en`, `hi`, `gu` currently have `0` approved records.

## 2. Current Measured Values
- `total_submissions`: `0` | `approved_records`: `0` | `export_eligible_records`: `0` | `dataset_readiness`: `NOT_READY`.

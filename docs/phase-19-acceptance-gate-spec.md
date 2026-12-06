# FinSahayakLM V2 — Phase 19 Acceptance Gate Specification
Implemented in [acceptance_gate.py](file:///c:/soni/finshahayak_lm/data/acceptance_gate.py):
- `evaluate_submission_acceptance()` returns `ACCEPTED`, `PENDING_REVIEW`, `REJECTED`, or `REVOKED`.
- `evaluate_corpus_acceptance_gate()` fails closed with `CORPUS_ACCEPTANCE_NOT_READY`, `DATASET_EXPORT_NOT_READY`, `TOKENIZER_NOT_READY`, and `PRETRAINING_NOT_READY` when `accepted_records == 0`.

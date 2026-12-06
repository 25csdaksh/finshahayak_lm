# FinSahayakLM V2 — Phase 161–180 Final Evidence-Based Report

- **Tests**: `.\.venv\Scripts\python.exe -m pytest -v` -> **136 passed, 0 failed, 0 skipped** in `8.73s` (exit code `0`).
- **Dataset & Rights Status**: `0` approved production records (`10` `AI_ASSISTED_DRAFT` entries in staging); RBI/SEBI/NPCI sources remain `PERMISSION_PENDING`.
- **Tokenizer Qualification**: `TOKENIZER_QUALIFICATION_BLOCKED_BY_DATA` (`TOKENIZER_NOT_READY`).
- **Training & Smoke Gate**: `SMOKE_TRAINING_BLOCKED_NO_ELIGIBLE_DATA`, `PRETRAINING_NOT_READY`, `SFT_NOT_READY`.
- **Checkpoint & Evaluation**: No genuine domain checkpoint exists; random-init outputs are never labeled as trained.
- **GPU Observations**: RTX 3050 6GB Laptop GPU verified (`1962.3` tok/s FP32, `5715.1` tok/s FP16).
- **Remaining Human Tasks**: Acquire, rights-clear, and human-verify Indian finance educational records (EN/HI/GU) before running tokenizer qualification and first smoke training.

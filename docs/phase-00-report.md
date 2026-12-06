# FinSahayakLM V2 — Phase 0 Final Report

## 1. Environment Findings
- **OS**: Windows
- **Python**: `3.11.9`
- **GPU**: `NVIDIA GeForce RTX 3050 Laptop GPU` (6,144 MiB / 6 GB VRAM), Driver `581.86`, CUDA `13.0` (verified via `nvidia-smi`).
- **PyTorch**: Not yet installed (`ModuleNotFoundError: No module named 'torch'`). Must be installed with CUDA support in Phase 1 before any training or GPU benchmarking.
- Full machine-readable output: [phase-00-environment.json](file:///c:/soni/finshahayak_lm/reports/phase-00-environment.json).

## 2. Architecture Recommendation
- **Model**: Llama-style Decoder-Only Transformer (RMSNorm, RoPE, SwiGLU, Causal Self-Attention), trained **completely from scratch** (random initialization).
- **Tokenizer**: Custom 32,000-token SentencePiece (BPE/Unigram) with byte-fallback, trained on balanced English, Hindi (Devanagari), and Gujarati corpora.
- **Separation of Concerns**: Model training (`data/`, `tokenizer/`, `model/`, `training/`, `evaluation/`) is strictly separated from runtime application & safety (`safety/`, `calculators/`, `rag/`, `document_ai/`, `backend/`, `frontend/`).
- Details: [system-architecture.md](file:///c:/soni/finshahayak_lm/docs/system-architecture.md).

## 3. Model Size Recommendation
- **Recommended Scenario**: **Moderate (~50M parameters)** — 12 layers, $d_{model}=512$, 8 heads, $d_{ffn}=1376$, context length 1024, vocab 32,000.
- Details: [compute-budget.md](file:///c:/soni/finshahayak_lm/docs/compute-budget.md) and [phase-00-feasibility.json](file:///c:/soni/finshahayak_lm/reports/phase-00-feasibility.json).

## 4. VRAM Feasibility
- **Conservative (~25M)**: ~2.0–2.8 GB peak training VRAM — High feasibility.
- **Moderate (~50M)**: ~3.2–4.5 GB peak training VRAM (FP16/BF16 + AdamW + gradient checkpointing) — High feasibility, safe margin under Windows WDDM.
- **Experimental (~110M)**: ~5.0–5.8 GB peak training VRAM — Low/Risky feasibility due to Windows WDDM display overhead (~0.5–0.8 GB).

## 5. Dataset Feasibility
- A 50M parameter model requires ~1.0B tokens at Chinchilla-optimal scaling (20 tokens/param).
- Curating 1.0B clean Indian financial tokens across EN/HI/GU is challenging; we recommend combining clean general EN/HI/GU educational text with high-density Indian financial corpora (RBI, SEBI, NPCI, NCFE).

## 6. Multilingual Risks
- **Gujarati Byte-Fallback Risk**: Gujarati UTF-8 characters are 3 bytes each. Underrepresentation in tokenizer training causes byte-level fragmentation, inflating sequence lengths by 3x–5x. Mitigation: oversample Gujarati and Hindi during tokenizer training and audit fertility before freezing.

## 7. Repository Structure
Created 19 directories: `configs/`, `data/`, `tokenizer/`, `model/`, `training/`, `evaluation/`, `inference/`, `safety/`, `calculators/`, `rag/`, `document_ai/`, `backend/`, `frontend/`, `scripts/`, `tests/`, `experiments/`, `checkpoints/`, `reports/`, `docs/`.

## 8. Files Created
- [README.md](file:///c:/soni/finshahayak_lm/README.md)
- [.gitignore](file:///c:/soni/finshahayak_lm/.gitignore)
- [pyproject.toml](file:///c:/soni/finshahayak_lm/pyproject.toml)
- [requirements.txt](file:///c:/soni/finshahayak_lm/requirements.txt)
- [project.yaml](file:///c:/soni/finshahayak_lm/configs/project.yaml)
- [project-charter.md](file:///c:/soni/finshahayak_lm/docs/project-charter.md)
- [technical-feasibility.md](file:///c:/soni/finshahayak_lm/docs/technical-feasibility.md)
- [compute-budget.md](file:///c:/soni/finshahayak_lm/docs/compute-budget.md)
- [system-architecture.md](file:///c:/soni/finshahayak_lm/docs/system-architecture.md)
- [env_audit.py](file:///c:/soni/finshahayak_lm/scripts/env_audit.py)
- [artifact_hash.py](file:///c:/soni/finshahayak_lm/scripts/artifact_hash.py)
- [test_foundation.py](file:///c:/soni/finshahayak_lm/tests/test_foundation.py)
- [phase-00-environment.json](file:///c:/soni/finshahayak_lm/reports/phase-00-environment.json)
- [phase-00-feasibility.json](file:///c:/soni/finshahayak_lm/reports/phase-00-feasibility.json)
- [phase-00-tests.json](file:///c:/soni/finshahayak_lm/reports/phase-00-tests.json)
- [phase-00-report.md](file:///c:/soni/finshahayak_lm/docs/phase-00-report.md)

## 9. Tests Executed
- Command: `python -m unittest discover -s tests -v`
- Result: **6/6 tests passed** in `0.150s` (`OK`).

## 10. Limitations
- PyTorch with CUDA is not yet installed in the Python 3.11.9 environment.
- No training benchmarks have been run; wall-clock training times are not estimated.
- A 50M scratch-trained model cannot match large pretrained LLMs on open-ended reasoning.

## 11. Risks
- **VRAM OOM** on Windows WDDM if batch size or sequence length is pushed too high.
- **Gujarati/Hindi data scarcity** for domain-specific Indian finance.
- **Hallucinated financial numbers** if the SLM is not strictly paired with `calculators/` and `rag/`.

## 12. Final Verdict
**PASS WITH LIMITATIONS**

*(Foundation, governance, architecture, and tests are ready; CUDA-enabled PyTorch must be installed before Phase 1.)*

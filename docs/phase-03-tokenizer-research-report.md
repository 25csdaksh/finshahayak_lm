# FinSahayakLM V2 — Phase 3 Multilingual Tokenizer Research & Feasibility Report

## 1. Executive Summary
Completed multilingual tokenizer architecture research, small-model vocabulary compatibility analysis, and implemented the controlled tokenizer experimentation framework ([framework.py](file:///c:/soni/finshahayak_lm/tokenizer/framework.py)). Because the approved training corpus is currently **0 records**, real tokenizer training is **BLOCKED**. All **42/42** tests pass.

## 2. Project Status
Phases 0–2.5 approved; approved corpus = `0` records; human authoring pilot = `PLANNED`.

## 3. Repository Inspection
Inspected `tokenizer/` (previously empty), `data/`, `configs/project.yaml`, and `scripts/artifact_hash.py`. Reused `DatasetRecord` and SHA-256 manifest utilities.

## 4. Architecture Comparison
Evaluated **Byte-level BPE**, **Unicode/codepoint-aware BPE**, **SentencePiece Unigram**, and **SentencePiece BPE** across EN/HI/GU efficiency, Gujarati/Devanagari script handling, ₹/numeric preservation, and OOV behavior.

## 5. Tokenizer Recommendation
Recommend **SentencePiece Unigram (with byte fallback)** as the primary candidate and **SentencePiece BPE** as the alternative, subject to empirical fertility benchmarking once an approved corpus exists.

## 6. Recommendation Rationale
Unigram probabilistic subword segmentation handles agglutinative/inflectional Hindi and Gujarati morphology cleanly while byte fallback guarantees zero `<unk>` tokens.

## 7. Vocabulary Size Analysis
Evaluated 4K, 8K, 12K, 16K, 24K, and 32K. Final selection is **deferred** until real corpus fertility and rare-word fragmentation are measured.

## 8. Multilingual Design
Supports English, Hindi (Devanagari), Gujarati, Romanized Hindi/Gujarati, and code-switched financial text with NFC-only normalization.

## 9. Gujarati / Hindi Considerations
Gujarati (`U+0A80–U+0AFF`) and Devanagari (`U+0900–U+097F`) 3-byte UTF-8 sequences risk 3x–5x sequence inflation under pure byte-level tokenization if underrepresented.

## 10. Numerical and Financial Terminology Handling
Preserves `₹`, decimals, percentages, dates, and abbreviations (`UPI`, `IFSC`, `RBI`, `SEBI`, `EMI`, `SIP`, `FD`, `GST`).

## 11. Implementation Details
Implemented `check_corpus_gate()`, `ReferenceByteTokenizer`, `evaluate_tokenizer_on_fixtures()`, and `estimate_embedding_and_softmax_params()` in `tokenizer/framework.py`.

## 12. Files Created
- `tokenizer/__init__.py`
- `tokenizer/framework.py`
- `tests/test_phase3_tokenizer.py`
- `docs/phase-03-tokenizer-research-report.md`
- `reports/phase-03-tokenizer-architecture-comparison.json`
- `reports/phase-03-vocabulary-feasibility.json`
- `reports/phase-03-multilingual-evaluation.json`
- `reports/phase-03-model-compatibility.json`
- `reports/phase-03-resource-estimates.json`
- `reports/phase-03-tests.json`

## 13. Files Modified
None.

## 14. Files Unchanged
All Phase 0–2.5 modules, configs, and tests.

## 15. Testing Methodology
Unit tests for empty/unapproved corpus gating, EN/HI/GU/mixed round-trip preservation, SHA-256 serialization integrity, and embedding parameter cost calculation.

## 16. Exact Test Results
`.\.venv\Scripts\python.exe -m pytest -v`: **42 passed, 0 failed, 0 skipped** in `5.96s`.

## 17. Real Corpus vs. Synthetic Fixture Distinction
All round-trip and fertility checks in Phase 3 used `ReferenceByteTokenizer` on **synthetic unit-test fixtures only**; no real corpus was evaluated.

## 18. Actual Benchmarks
None executed (corpus = 0 records).

## 19. Estimates and Assumptions
At $d_{model}=512$, a 32K vocab costs `32,768,000` params untied (`16,384,000` tied); 16K costs `16,384,000` untied (`8,192,000` tied).

## 20. GPU / CPU Resource Analysis
Tokenizer training is CPU/RAM-bound; RTX 3050 6GB VRAM is not required for SentencePiece training.

## 21. Limitations
Approved corpus is `0` records; `sentencepiece` is not yet installed.

## 22. Security and Licensing Controls
`check_corpus_gate()` raises `TokenizerTrainingBlockedError` on empty or unapproved corpora.

## 23. Corpus Readiness Status
**NOT READY** (`0` approved records).

## 24. Tokenizer Training Readiness
**BLOCKED** until approved corpus is acquired.

## 25. Final Verdict
**PASS WITH LIMITATIONS — RESEARCH COMPLETE, CORPUS BLOCKED**

## 26. Recommended Next Phase
Acquire rights-cleared EN/HI/GU corpus before running real SentencePiece tokenizer experiments.

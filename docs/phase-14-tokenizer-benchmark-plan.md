# FinSahayakLM V2 — Phase 14 Tokenizer Benchmark Plan
- **Candidates**: SentencePiece Unigram (with byte fallback), SentencePiece BPE (with byte fallback), ReferenceByteTokenizer.
- **Metrics**: Compression ratio, tokens/char, tokens/word (fertility) per language (`en`, `hi`, `gu`), `₹`/numeric preservation, and training time/RAM.
- **Status**: Deferred until `evaluate_tokenizer_readiness()` returns `READY`.

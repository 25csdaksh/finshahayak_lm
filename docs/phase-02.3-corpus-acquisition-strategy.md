# FinSahayakLM V2 — Phase 2.3 Corpus Acquisition Strategy

## 1. Multi-Track Acquisition Plan
1. **Publisher Permission Track**: Formal written requests to RBI, SEBI, NPCI, and IRDAI using [permission-request-template.md](file:///c:/soni/finshahayak_lm/docs/templates/permission-request-template.md). Unanswered requests are never treated as approvals.
2. **Open-Licensed Dataset Track**: Audit dataset-level content licenses (CC-BY-4.0, CC0, GODL-India) separately from software licenses (MIT/Apache-2.0). Track attribution, share-alike (SA), and commercial-use restrictions per source.
3. **Human-Authored Original Content Track**: Commission/author original educational content in English, Hindi, and Gujarati following [phase-02.3-original-content-guidelines.md](file:///c:/soni/finshahayak_lm/docs/phase-02.3-original-content-guidelines.md).
4. **Verified Public-Domain Track**: Only ingest public-domain material where public-domain status is affirmatively verified.

## 2. Dataset Size Feasibility (50M-Class Scratch-Trained Model)
> [!NOTE]
> These ranges are planning estimates, not universal minimum thresholds.

- **Minimum Exploratory Corpus**: ~5M–20M tokens. Useful for validating tokenizer fertility, training loop stability, and loss convergence, **not** sufficient for fluent multilingual financial Q&A.
- **Useful Pretraining Corpus**: ~200M–500M tokens. Enables basic domain vocabulary and structured educational patterns when paired with RAG, though open-ended reasoning remains limited.
- **Ambitious Multilingual Corpus**: ~1.0B+ tokens (Chinchilla 20x for 50M params). Requires substantial multi-source open-licensed prose across EN/HI/GU.

**Expected Limitations of a 50M Model on Limited Data**: Narrow factual recall, higher risk of repetition, and dependence on `rag/` and `calculators/` for accurate numbers and up-to-date rules.

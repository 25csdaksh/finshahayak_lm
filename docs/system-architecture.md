# FinSahayakLM V2 — System Architecture

FinSahayakLM V2 strictly separates **Model Training Infrastructure** from **Application & Safety Infrastructure**.

```mermaid
flowchart LR
    subgraph Training ["Model Training Pipeline (Offline)"]
        D1[data/ Ingestion & Cleaning] --> T1[tokenizer/ EN-HI-GU]
        T1 --> M1[model/ Decoder-Only Transformer]
        M1 --> TR1[training/ Pretraining & SFT]
        TR1 --> E1[evaluation/ Gen & Perplexity]
        E1 --> C1[checkpoints/ + SHA-256]
    end

    subgraph App ["Application & Safety Infrastructure (Runtime)"]
        U[frontend/ UI] --> B[backend/ API]
        B --> S[safety/ Guardrails & Abstention]
        B --> CALC[calculators/ Deterministic Math]
        B --> RAG[rag/ Verified Financial Docs]
        B --> DOC[document_ai/ Doc Understanding]
        B --> INF[inference/ Local SLM]
        C1 -.-> INF
    end
```

## Component Responsibilities

1. **Dataset Ingestion (`data/`)**: Provenance-tracked acquisition of EN/HI/GU financial and general educational corpora.
2. **Dataset Cleaning (`data/`)**: Deduplication, Unicode normalization (NFC), PII redaction, and quality filtering.
3. **Multilingual Corpus Preparation (`data/`)**: Balanced EN/HI/GU mixing and binary token-shard generation.
4. **Tokenizer Training (`tokenizer/`)**: 32k SentencePiece tokenizer with byte-fallback and fertility auditing for Gujarati/Hindi.
5. **Transformer Implementation (`model/`)**: Clean Llama-style decoder-only architecture (RMSNorm, RoPE, SwiGLU).
6. **Pretraining (`training/`)**: Mixed-precision causal LM training with deterministic seeding and gradient accumulation.
7. **Instruction Tuning (`training/`)**: SFT on curated Indian financial Q&A and abstention examples.
8. **Evaluation (`evaluation/`)**: Perplexity, generation-based QA, abstention accuracy, and RAG faithfulness.
9. **Safety Layer (`safety/`)**: Pre- and post-generation guardrails, regulated-advice detection, and mandatory disclaimers.
10. **Financial Calculators (`calculators/`)**: Deterministic Python functions for EMI, SIP, compound interest, and basic tax slabs.
11. **RAG (`rag/`)**: Retrieval over verified RBI/SEBI/NPCI/tax documents to ground model responses.
12. **Document AI (`document_ai/`)**: Parsing and explaining financial documents (e.g., bank statements, loan terms) without hallucinating numbers.
13. **Backend (`backend/`)**: Orchestration API routing queries to calculators, RAG, safety, and local inference.
14. **Frontend (`frontend/`)**: User-facing educational interface with clear non-advisory disclaimers.

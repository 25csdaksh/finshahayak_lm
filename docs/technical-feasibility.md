# FinSahayakLM V2 — Technical Feasibility & Research

This document synthesizes the 12 core research areas for building a scratch-trained multilingual SLM on a single **NVIDIA RTX 3050 Laptop GPU (6GB VRAM)**.

> [!NOTE]
> Throughout this document, claims are explicitly categorized into **Verified Facts**, **Estimates**, **Recommendations**, and **Unknowns**.

---

## 1. Scratch-Trained SLM Development Methodology
- **Verified Facts**: Training a language model from random initialization requires significantly more tokens per parameter than fine-tuning a pretrained model. Chinchilla scaling laws (Hoffmann et al., 2022) establish an approximate compute-optimal ratio of ~20 tokens per parameter, while smaller models trained for inference efficiency often benefit from over-training (e.g., 50–100+ tokens per parameter).
- **Recommendations**: Follow a staged pipeline: (1) Domain & multilingual corpus curation -> (2) Custom multilingual tokenizer -> (3) Decoder-only Transformer pretraining -> (4) Instruction fine-tuning (SFT) -> (5) Generation-based evaluation + RAG integration.

## 2. Realistic Model Parameter Ranges for RTX 3050 6GB
- **Verified Facts**: The target GPU has **6,144 MiB (6 GB) VRAM** (verified via `nvidia-smi`).
- **Estimates**: With FP16/BF16 mixed precision, AdamW optimizer states (FP32 master weights + momentum + variance = 12 bytes/param), gradients (2 bytes/param), and activations, a 6GB VRAM budget realistically supports **20M to 120M parameters** during training (with gradient checkpointing and small micro-batches).
- **Recommendations**: Target **~50M parameters** (Moderate scenario) as the primary baseline.

## 3. GPU Memory Requirements (Training vs. Inference)
- **Verified Facts**:
  - Standard AdamW in mixed precision requires ~16 bytes per parameter for model state alone (2B FP16 weights + 2B FP16 grads + 4B FP32 master weights + 4B m + 4B v).
  - Inference in FP16 requires ~2 bytes per parameter plus KV-cache memory.
- **Estimates**: A 50M parameter model requires ~0.8 GB for static training states, leaving ~5.2 GB for activations, CUDA context (~0.5–0.8 GB on Windows WDDM), and batch buffers. Inference in FP16 requires <0.2 GB for weights.
- **Unknowns**: Exact peak VRAM on Windows WDDM varies with background desktop compositor usage.

## 4. Dataset Size Requirements and Limitations
- **Verified Facts**: A 50M parameter model at Chinchilla-optimal scaling (20 tokens/param) needs ~1B tokens. Over-training to 40–60 tokens/param requires 2B–3B tokens.
- **Estimates**: Curating 1B–2B clean, domain-specific Indian financial tokens across EN/HI/GU is challenging without relying on generic web crawls.
- **Recommendations**: Combine general clean EN/HI/GU educational text (for grammar/fluency) with high-density Indian financial education corpora (RBI, SEBI, NPCI, NCFE, banking/tax guides).

## 5. Tokenizer Strategies for English, Hindi, and Gujarati
- **Verified Facts**: SentencePiece (Unigram or BPE) with byte-fallback handles arbitrary Unicode text without `<unk>` tokens.
- **Recommendations**: Train a custom **32,000-token SentencePiece (BPE or Unigram)** tokenizer with byte-fallback enabled, trained on a balanced sample of English, Hindi (Devanagari), and Gujarati scripts.

## 6. Gujarati Tokenization and Byte-Fallback Risks
- **Verified Facts**: Gujarati script (Unicode block U+0A80–U+0AFF) uses UTF-8 3-byte sequences per character. If Gujarati is underrepresented in tokenizer training, words fragment into raw UTF-8 bytes, inflating sequence length by 3x–5x and degrading context window efficiency.
- **Recommendations**: Oversample Gujarati and Hindi during tokenizer training (e.g., 40% EN, 30% HI, 30% GU) and measure **fertility** (tokens per word) and **byte-fallback rate** before freezing the tokenizer.

## 7. Decoder-Only Transformer Architecture Options
- **Verified Facts**: Modern SLMs (Llama-style) use Pre-Norm RMSNorm, RoPE (Rotary Position Embeddings), SwiGLU activations, and Causal Self-Attention (optionally Grouped-Query Attention).
- **Recommendations**: Adopt a clean **Llama-style Decoder-Only Transformer** (RMSNorm, RoPE, SwiGLU, tied or untied embeddings).

## 8. Pretraining Strategy
- **Recommendations**: Causal Language Modeling (next-token prediction) with cosine learning rate schedule, linear warmup, AdamW, gradient clipping (1.0), and gradient accumulation to achieve effective batch sizes of 64–128 sequences.

## 9. Instruction Fine-Tuning (SFT) Strategy
- **Recommendations**: After pretraining, fine-tune on curated, high-quality Q&A, explanation, and abstention examples in EN/HI/GU using loss masking on prompt tokens (computing loss only on assistant responses).

## 10. Generation-Based Evaluation Methodology
- **Verified Facts**: Perplexity alone does not measure factual accuracy, instruction following, or abstention quality.
- **Recommendations**: Evaluate using (1) Held-out validation perplexity per language (EN/HI/GU), (2) Generation-based QA accuracy on Indian financial concepts, (3) Abstention rate on out-of-scope/advisory prompts, and (4) RAG faithfulness.

## 11. Model Limitations & Realistic Quality Expectations
- **Verified Facts**: A 25M–110M parameter scratch-trained model **cannot** compete with large pretrained LLMs (7B–70B+) on open-ended reasoning, broad world knowledge, or complex multi-hop synthesis.
- **Recommendations**: Scope the model strictly to **domain-specific financial education**, **template/retrieval-grounded explanations**, and **safe abstention**, offloading all math to `calculators/` and facts to `rag/`.

## 12. Reproducibility & Artifact Governance
- **Recommendations**: Enforce deterministic seeds, SHA-256 checkpoint manifests, dataset versioning, and immutable experiment logs as defined in [Project Charter](project-charter.md).

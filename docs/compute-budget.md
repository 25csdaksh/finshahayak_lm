# FinSahayakLM V2 — Compute Budget & VRAM Scenarios

All estimates below are for **NVIDIA RTX 3050 Laptop GPU (6,144 MiB / 6.0 GB VRAM)** on **Windows (WDDM)** using **FP16/BF16 mixed precision** with **AdamW** and **gradient checkpointing**.

> [!IMPORTANT]
> Exact training wall-clock time is **not** promised here because no benchmark has been run yet (PyTorch CUDA is not yet installed in the environment).

## Scenario Comparison

| Metric | Conservative | Moderate (Recommended) | Experimental |
| :--- | :--- | :--- | :--- |
| **Parameter Count** | ~25M | ~50M | ~110M |
| **Layers ($L$)** | 8 | 12 | 16 |
| **Hidden Dim ($d_{model}$)** | 384 | 512 | 768 |
| **Attention Heads** | 6 | 8 | 12 |
| **FFN Dim (SwiGLU)** | 1024 | 1376 | 2048 |
| **Vocab Size** | 32,000 | 32,000 | 32,000 |
| **Context Length** | 512 | 1024 | 1024 |
| **Param Memory (FP16)** | ~50 MB | ~100 MB | ~220 MB |
| **Optimizer + Grads (AdamW)** | ~350 MB | ~700 MB | ~1,540 MB |
| **Est. Peak Training VRAM** | ~2.0 – 2.8 GB | ~3.2 – 4.5 GB | ~5.0 – 5.8 GB (tight) |
| **Micro-Batch Size** | 8–16 | 4–8 | 1–2 (with grad ckpt) |
| **Dataset Token Req. (20x)** | ~500M tokens | ~1.0B tokens | ~2.2B tokens |
| **6GB VRAM Feasibility** | **High** (comfortable) | **High** (recommended) | **Low/Risky** (OOM risk on WDDM) |

## Expected Limitations per Scenario

1. **Conservative (~25M)**:
   - Very fast iteration and safe VRAM headroom, but limited capacity for 3 languages (EN/HI/GU) simultaneously. Higher risk of shallow explanations.
2. **Moderate (~50M) — Recommended**:
   - Best balance of multilingual capacity and 6GB VRAM safety margin on Windows WDDM. Still requires RAG for factual grounding and cannot perform complex multi-hop reasoning.
3. **Experimental (~110M)**:
   - Approaches the 6GB VRAM ceiling once Windows display memory (~0.5–0.8 GB) and 1024-token activations are included. High risk of CUDA OOM without aggressive gradient checkpointing and tiny micro-batches (batch size 1–2), which slows throughput.

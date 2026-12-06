"""
Phase 10 TEST_ONLY GPU Scaling, Context, Batch & Stability Benchmark.
Reuses Phase 4 33.5M model and Phase 5 training engine.
"""

import json
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List

import torch

from model.config import ModelConfig
from model.transformer import FinSahayakTransformer
from training.checkpoint import load_and_verify_checkpoint, save_checkpoint
from training.config import TrainingConfig
from training.data_loader import compute_dataset_fingerprint, prepare_causal_batches
from training.engine import run_training_steps


def _run_single_config(batch_size: int, seq_len: int, grad_accum: int, num_batches: int = 4) -> Dict[str, Any]:
    device = torch.device("cuda:0")
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(device)
    mib = 1024 ** 2

    m_cfg = ModelConfig()
    gen = torch.Generator().manual_seed(42)
    seqs = [
        torch.randint(1, m_cfg.vocab_size, (seq_len + 1,), generator=gen).tolist()
        for _ in range(batch_size * num_batches)
    ]
    batches = prepare_causal_batches(seqs, batch_size=batch_size, seq_length=seq_len, seed=42)
    t_cfg = TrainingConfig(
        model=m_cfg,
        batch_size=batch_size,
        seq_length=seq_len,
        grad_accum_steps=grad_accum,
        warmup_steps=1,
        max_steps=100,
        precision="fp16",
        device="cuda",
        seed=42,
    )
    model = FinSahayakTransformer(m_cfg)
    try:
        t0 = time.perf_counter()
        res = run_training_steps(model, batches, t_cfg)
        torch.cuda.synchronize(device)
        dur = time.perf_counter() - t0
        peak_alloc = round(torch.cuda.max_memory_allocated(device) / mib, 2)
        peak_res = round(torch.cuda.max_memory_reserved(device) / mib, 2)
        tokens = batch_size * seq_len * num_batches
        out = {
            "batch_size": batch_size,
            "seq_len": seq_len,
            "grad_accum": grad_accum,
            "status": "PASSED",
            "oom": False,
            "optimizer_updates": res["global_step"],
            "last_loss": round(res["last_loss"], 4),
            "peak_allocated_mib": peak_alloc,
            "peak_reserved_mib": peak_res,
            "duration_sec": round(dur, 3),
            "tokens_per_sec": round(tokens / max(dur, 1e-6), 1),
        }
    except RuntimeError as exc:
        out = {
            "batch_size": batch_size,
            "seq_len": seq_len,
            "grad_accum": grad_accum,
            "status": "OOM_OR_ERROR",
            "oom": "OutOfMemoryError" in str(exc),
            "error": str(exc),
        }
    finally:
        del model
        torch.cuda.empty_cache()
    return out


def main() -> int:
    if not torch.cuda.is_available():
        print("CUDA not available")
        return 1

    torch.cuda.init()
    out_dir = Path("reports")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Context-length benchmark (batch=1)
    ctx_results = [_run_single_config(1, s, 1, 2) for s in (256, 512, 1024)]
    (out_dir / "phase-10-context-benchmark.json").write_text(json.dumps({"phase": 10, "results": ctx_results}, indent=2), encoding="utf-8")

    # 2. Batch-size benchmark (seq=512)
    batch_results = [_run_single_config(b, 512, 1, 2) for b in (1, 2, 4)]
    (out_dir / "phase-10-batch-benchmark.json").write_text(json.dumps({"phase": 10, "results": batch_results}, indent=2), encoding="utf-8")

    # 3. Longer stability run (25 optimizer updates: batch=2, seq=512, grad_accum=2 -> 50 batches)
    stab = _run_single_config(2, 512, 2, 50)
    (out_dir / "phase-10-training-stability.json").write_text(json.dumps({"phase": 10, "stability_run": stab}, indent=2), encoding="utf-8")

    # 4. Gradient accumulation validation
    ga_results = [_run_single_config(1, 256, ga, 4) for ga in (1, 2, 4)]
    (out_dir / "phase-10-gradient-accumulation.json").write_text(json.dumps({"phase": 10, "results": ga_results}, indent=2), encoding="utf-8")

    # 5. Checkpoint resume stability
    m_cfg = ModelConfig()
    t_cfg = TrainingConfig(model=m_cfg, batch_size=2, seq_length=256, grad_accum_steps=1, max_steps=10, precision="fp16", device="cuda")
    m = FinSahayakTransformer(m_cfg)
    opt = torch.optim.AdamW(m.parameters(), lr=3e-4)
    fp = compute_dataset_fingerprint([[1, 2, 3]])
    with tempfile.TemporaryDirectory() as tmpdir:
        ckpt = Path(tmpdir) / "res.pt"
        save_checkpoint(ckpt, m, opt, None, 2, 0, t_cfg, fp, "TOK", "EXP10")
        loaded = load_and_verify_checkpoint(ckpt, t_cfg, fp, "TOK")
        resume_ok = loaded["global_step"] == 2
    (out_dir / "phase-10-checkpoint-resume.json").write_text(json.dumps({"phase": 10, "resume_verified": resume_ok}, indent=2), encoding="utf-8")

    print("Context:", ctx_results)
    print("Batch:", batch_results)
    print("Stability (25 updates):", stab)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

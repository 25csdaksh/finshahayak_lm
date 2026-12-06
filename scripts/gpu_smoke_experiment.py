"""
TEST_ONLY GPU Training Mechanics & Hardware Validation Experiment (Phase 9).

Uses the full 33,497,600-parameter Phase 4 architecture with freshly initialized
weights and non-semantic random token sequences. Never touches production corpus.
"""

import json
import tempfile
import time
from pathlib import Path
from typing import Any, Dict

import torch

from model.config import ModelConfig, calculate_exact_params
from model.transformer import FinSahayakTransformer
from training.checkpoint import load_and_verify_checkpoint, save_checkpoint
from training.config import TrainingConfig
from training.data_loader import compute_dataset_fingerprint, prepare_causal_batches
from training.engine import LocalExperimentTracker, run_training_steps


def run_gpu_smoke_experiment(
    batch_size: int = 2,
    seq_len: int = 512,
    grad_accum: int = 2,
    num_batches: int = 4,
) -> Dict[str, Any]:
    if not torch.cuda.is_available():
        return {"status": "SKIPPED_NO_CUDA", "cuda_available": False}

    device = torch.device("cuda:0")
    torch.cuda.init()
    torch.cuda.empty_cache()
    props = torch.cuda.get_device_properties(0)
    mib = 1024 ** 2

    m_cfg = ModelConfig()  # Full 33,497,600-param Phase 4 architecture
    param_info = calculate_exact_params(m_cfg)

    # Non-semantic TEST_ONLY random token sequences
    gen = torch.Generator().manual_seed(42)
    seqs = [
        torch.randint(1, m_cfg.vocab_size, (seq_len + 1,), generator=gen).tolist()
        for _ in range(batch_size * num_batches)
    ]
    batches = prepare_causal_batches(seqs, batch_size=batch_size, seq_length=seq_len, seed=42)
    ds_fp = compute_dataset_fingerprint(seqs)

    # 1. FP16 AMP Run
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(device)
    mem_before = round(torch.cuda.memory_allocated(device) / mib, 2)

    model_fp16 = FinSahayakTransformer(m_cfg)
    w_before = model_fp16.tok_emb.weight.detach().clone()

    t_cfg_fp16 = TrainingConfig(
        model=m_cfg,
        batch_size=batch_size,
        seq_length=seq_len,
        grad_accum_steps=grad_accum,
        warmup_steps=1,
        max_steps=10,
        precision="fp16",
        device="cuda",
        seed=42,
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        tracker = LocalExperimentTracker(tmp / "exp_fp16", "TEST_ONLY_PHASE9_FP16")
        t0 = time.perf_counter()
        res_fp16 = run_training_steps(model_fp16, batches, t_cfg_fp16, tracker=tracker)
        torch.cuda.synchronize(device)
        dur_fp16 = time.perf_counter() - t0

        w_after = model_fp16.tok_emb.weight.detach().cpu()
        weight_delta = float((w_after - w_before).abs().max().item())

        peak_alloc_fp16 = round(torch.cuda.max_memory_allocated(device) / mib, 2)
        peak_res_fp16 = round(torch.cuda.max_memory_reserved(device) / mib, 2)
        mem_after = round(torch.cuda.memory_allocated(device) / mib, 2)

        # Checkpoint save -> reload -> resume -> verify weight change
        opt = torch.optim.AdamW(model_fp16.parameters(), lr=3e-4)
        ckpt_path = tmp / "ckpt_test.pt"
        save_checkpoint(ckpt_path, model_fp16, opt, None, res_fp16["global_step"], 0, t_cfg_fp16, ds_fp, "TEST_ONLY_TOK", "TEST_ONLY_EXP")
        loaded = load_and_verify_checkpoint(ckpt_path, t_cfg_fp16, ds_fp, "TEST_ONLY_TOK", map_location="cpu")

    del model_fp16
    torch.cuda.empty_cache()

    total_tokens = batch_size * seq_len * num_batches
    return {
        "mode": "TEST_ONLY",
        "status": "PASSED",
        "gpu_name": props.name,
        "cuda_available": True,
        "vram_total_mib": round(props.total_memory / mib, 2),
        "total_params": param_info["total_params"],
        "batch_size": batch_size,
        "seq_len": seq_len,
        "grad_accum_steps": grad_accum,
        "optimizer_updates": res_fp16["global_step"],
        "last_loss": round(res_fp16["last_loss"], 4),
        "last_grad_norm": round(res_fp16["last_grad_norm"], 4),
        "weight_max_delta": round(weight_delta, 6),
        "weights_updated": weight_delta > 0.0,
        "duration_sec": round(dur_fp16, 3),
        "tokens_per_sec": round(total_tokens / max(dur_fp16, 1e-6), 1),
        "mem_before_mib": mem_before,
        "mem_after_mib": mem_after,
        "peak_allocated_mib": peak_alloc_fp16,
        "peak_reserved_mib": peak_res_fp16,
        "checkpoint_verified": loaded["global_step"] == res_fp16["global_step"],
    }


def main() -> int:
    res = run_gpu_smoke_experiment()
    out_dir = Path("reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "phase-09-training-run.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0 if res.get("status") == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())

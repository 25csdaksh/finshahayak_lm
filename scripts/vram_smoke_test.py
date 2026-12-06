"""
Representative CUDA VRAM smoke test for the ~50M parameter Moderate scenario.

Measures actual allocated, reserved, and peak VRAM for a single forward/backward
step without training or saving checkpoints.
"""

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict


def _get_system_gpu_used_mib() -> int | None:
    try:
        res = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        return int(res.stdout.strip().splitlines()[0])
    except Exception:
        return None


def run_vram_smoke_test(batch_size: int = 4, seq_len: int = 1024) -> Dict[str, Any]:
    result: Dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "batch_size": batch_size,
        "sequence_length": seq_len,
        "precision": "fp16_amp",
        "optimizer": "AdamW",
        "status": "not_run",
        "total_params": 0,
        "allocated_vram_mib": 0.0,
        "reserved_vram_mib": 0.0,
        "peak_allocated_vram_mib": 0.0,
        "peak_reserved_vram_mib": 0.0,
        "system_gpu_used_mib": None,
        "error": None,
    }

    try:
        import torch
        import torch.nn as nn
    except ImportError as exc:
        result["status"] = "skipped_no_torch"
        result["error"] = str(exc)
        return result

    if not torch.cuda.is_available():
        result["status"] = "skipped_no_cuda"
        result["error"] = "CUDA not available"
        return result

    device = torch.device("cuda:0")
    torch.cuda.init()
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(device)

    try:
        vocab_size = 32000
        d_model = 512
        nhead = 8
        dim_feedforward = 1376
        num_layers = 12

        embed = nn.Embedding(vocab_size, d_model).to(device)
        layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            batch_first=True,
        )
        encoder = nn.TransformerEncoder(layer, num_layers=num_layers).to(device)
        head = nn.Linear(d_model, vocab_size, bias=False).to(device)

        params = list(embed.parameters()) + list(encoder.parameters()) + list(head.parameters())
        result["total_params"] = sum(p.numel() for p in params)

        optimizer = torch.optim.AdamW(params, lr=3e-4)
        scaler = torch.amp.GradScaler("cuda")

        x = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)
        y = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)

        optimizer.zero_grad(set_to_none=True)
        with torch.amp.autocast("cuda", dtype=torch.float16):
            h = encoder(embed(x))
            logits = head(h)
            loss = nn.functional.cross_entropy(logits.view(-1, vocab_size), y.view(-1))

        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        torch.cuda.synchronize(device)

        mib = 1024 ** 2
        result["allocated_vram_mib"] = round(torch.cuda.memory_allocated(device) / mib, 2)
        result["reserved_vram_mib"] = round(torch.cuda.memory_reserved(device) / mib, 2)
        result["peak_allocated_vram_mib"] = round(torch.cuda.max_memory_allocated(device) / mib, 2)
        result["peak_reserved_vram_mib"] = round(torch.cuda.max_memory_reserved(device) / mib, 2)
        result["system_gpu_used_mib"] = _get_system_gpu_used_mib()
        result["status"] = "passed"

    except torch.cuda.OutOfMemoryError as exc:
        result["status"] = "oom"
        result["error"] = str(exc)
    except Exception as exc:
        result["status"] = "error"
        result["error"] = str(exc)
    finally:
        torch.cuda.empty_cache()

    return result


def main() -> int:
    res = run_vram_smoke_test()
    out_path = Path("reports/phase-01-vram-smoke-test.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} (status={res['status']}, peak_alloc={res['peak_allocated_vram_mib']} MiB)")
    return 0 if res["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())

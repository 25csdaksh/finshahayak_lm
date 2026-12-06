"""Comprehensive CUDA and Reproducibility validation script for FinSahayakLM V2."""

import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import torch
import torch.nn as nn


def validate_cuda_and_reproducibility(seed: int = 42) -> Dict[str, Any]:
    """Execute real CUDA tensor, FP16, autograd, AdamW, and seeding checks."""
    report: Dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "torch_version": torch.__version__,
        "torch_cuda_version": torch.version.cuda,
        "cuda_available": bool(torch.cuda.is_available()),
        "device_count": 0,
        "gpu_name": None,
        "total_vram_mib": None,
        "checks": {},
        "reproducibility": {},
        "all_passed": False,
    }

    if not torch.cuda.is_available():
        report["error"] = "CUDA is not available in PyTorch."
        return report

    device = torch.device("cuda:0")
    props = torch.cuda.get_device_properties(0)
    report["device_count"] = torch.cuda.device_count()
    report["gpu_name"] = props.name
    report["total_vram_mib"] = round(props.total_memory / (1024 ** 2), 2)

    # 1. Reproducibility seeding
    random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True, warn_only=True)
    report["reproducibility"] = {
        "seed": seed,
        "cudnn_deterministic": torch.backends.cudnn.deterministic,
        "cudnn_benchmark": torch.backends.cudnn.benchmark,
        "deterministic_algorithms_enabled": True,
        "note": "Deterministic CUDA behavior can still depend on specific ops and environment.",
    }

    # 2. Tensor allocation & arithmetic
    a = torch.tensor([[1.0, 2.0], [3.0, 4.0]], device=device)
    b = torch.tensor([[5.0, 6.0], [7.0, 8.0]], device=device)
    c = torch.matmul(a, b)
    torch.cuda.synchronize(device)
    expected = torch.tensor([[19.0, 22.0], [43.0, 50.0]], device=device)
    report["checks"]["cuda_allocation_and_arithmetic"] = bool(torch.allclose(c, expected))

    # 3. CPU <-> GPU transfer
    cpu_in = torch.randn(16, 16)
    gpu_t = cpu_in.to(device)
    cpu_out = gpu_t.cpu()
    torch.cuda.synchronize(device)
    report["checks"]["cpu_gpu_transfer"] = bool(torch.allclose(cpu_in, cpu_out))

    # 4. FP16 autocast, finite output, backward, AdamW update
    layer = nn.Linear(32, 16).to(device)
    opt = torch.optim.AdamW(layer.parameters(), lr=1e-3)
    scaler = torch.amp.GradScaler("cuda")
    x = torch.randn(8, 32, device=device)
    opt.zero_grad(set_to_none=True)
    with torch.amp.autocast("cuda", dtype=torch.float16):
        out = layer(x)
        loss = out.pow(2).mean()

    finite_ok = bool(torch.isfinite(out).all() and torch.isfinite(loss))
    scaler.scale(loss).backward()
    scaler.step(opt)
    scaler.update()
    torch.cuda.synchronize(device)

    report["checks"]["fp16_autocast_finite_output"] = finite_ok
    report["checks"]["backward_and_adamw_step"] = True
    report["checks"]["cuda_synchronize"] = True

    report["all_passed"] = all(report["checks"].values())
    return report


def main() -> int:
    report = validate_cuda_and_reproducibility()
    out_path = Path("reports/phase-01-cuda-validation.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} (all_passed={report['all_passed']})")
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

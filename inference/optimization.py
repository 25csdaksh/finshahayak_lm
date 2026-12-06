"""Phase 58: Model Compression, Dynamic Quantization & Inference Benchmarking."""
from __future__ import annotations

import time
from typing import Dict

import torch
import torch.nn as nn


def apply_dynamic_quantization_cpu(model: nn.Module) -> nn.Module:
    """Apply PyTorch CPU dynamic qint8 quantization to nn.Linear layers."""
    model_cpu = model.to("cpu").eval()
    return torch.ao.quantization.quantize_dynamic(
        model_cpu, {nn.Linear}, dtype=torch.qint8
    )


def benchmark_forward_latency(
    model: nn.Module, input_ids: torch.Tensor, runs: int = 5
) -> Dict[str, float]:
    """Measure average forward-pass latency in milliseconds."""
    model.eval()
    with torch.no_grad():
        _ = model(input_ids)
        t0 = time.perf_counter()
        for _ in range(runs):
            _ = model(input_ids)
        elapsed_ms = ((time.perf_counter() - t0) * 1000.0) / max(1, runs)
    return {"avg_latency_ms": round(elapsed_ms, 3), "runs": runs}

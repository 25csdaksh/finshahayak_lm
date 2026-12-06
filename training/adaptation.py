"""Phase 55: Model Adaptation & Parameter-Efficient Fine-Tuning (LoRA)."""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from typing import Dict

import torch
import torch.nn as nn


@dataclass(frozen=True)
class LoRAConfig:
    rank: int = 8
    alpha: float = 16.0
    dropout: float = 0.05


class LoRALinear(nn.Module):
    """Low-rank adapter wrapper compatible with FinSahayakTransformer nn.Linear layers."""

    def __init__(self, base_linear: nn.Linear, cfg: LoRAConfig) -> None:
        super().__init__()
        self.base = base_linear
        for p in self.base.parameters():
            p.requires_grad = False
        self.scaling = cfg.alpha / max(1, cfg.rank)
        self.lora_a = nn.Parameter(torch.empty(cfg.rank, base_linear.in_features))
        self.lora_b = nn.Parameter(torch.zeros(base_linear.out_features, cfg.rank))
        nn.init.kaiming_uniform_(self.lora_a, a=math.sqrt(5))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        base_out = self.base(x)
        lora_out = (x @ self.lora_a.t() @ self.lora_b.t()) * self.scaling
        return base_out + lora_out


def count_trainable_parameters(model: nn.Module) -> Dict[str, int]:
    """Return total, trainable, and frozen parameter counts."""
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return {
        "total_params": total,
        "trainable_params": trainable,
        "frozen_params": total - trainable,
    }


def fingerprint_artifact(payload: str) -> str:
    """Deterministic SHA-256 fingerprint for dataset or checkpoint metadata."""
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

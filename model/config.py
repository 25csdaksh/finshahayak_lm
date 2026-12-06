"""Validated architecture configuration and exact parameter-count calculator."""

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any, Dict


class ModelConfigError(ValueError):
    """Raised when model architecture configuration is invalid or violates scratch-only policy."""


@dataclass
class ModelConfig:
    vocab_size: int = 16000
    context_length: int = 1024
    n_layers: int = 8
    d_model: int = 512
    n_heads: int = 8
    d_ffn: int = 1376
    norm_type: str = "rmsnorm"
    pos_encoding: str = "rope"
    dropout: float = 0.0
    tied_embeddings: bool = True
    precision: str = "fp16"
    batch_size: int = 4
    grad_accum_steps: int = 8
    scratch_only: bool = True
    allow_pretrained_weights: bool = False

    def validate(self) -> None:
        if self.scratch_only is not True:
            raise ModelConfigError("scratch_only must be True.")
        if self.allow_pretrained_weights is not False:
            raise ModelConfigError("allow_pretrained_weights must be False.")
        if self.vocab_size <= 0 or self.context_length <= 0 or self.n_layers <= 0:
            raise ModelConfigError("vocab_size, context_length, and n_layers must be positive.")
        if self.d_model <= 0 or self.n_heads <= 0 or self.d_ffn <= 0:
            raise ModelConfigError("d_model, n_heads, and d_ffn must be positive.")
        if self.d_model % self.n_heads != 0:
            raise ModelConfigError(
                f"d_model ({self.d_model}) must be divisible by n_heads ({self.n_heads})."
            )
        if self.norm_type not in {"rmsnorm", "layernorm"}:
            raise ModelConfigError(f"Unsupported norm_type: '{self.norm_type}'")
        if self.pos_encoding not in {"rope", "learned"}:
            raise ModelConfigError(f"Unsupported pos_encoding: '{self.pos_encoding}'")
        if self.precision not in {"fp32", "fp16", "bf16"}:
            raise ModelConfigError(f"Unsupported precision: '{self.precision}'")
        if not (0.0 <= self.dropout < 1.0):
            raise ModelConfigError("dropout must be in [0.0, 1.0).")

    def config_sha256(self) -> str:
        payload = json.dumps(asdict(self), sort_keys=True).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()


def calculate_exact_params(cfg: ModelConfig) -> Dict[str, Any]:
    """
    Calculate exact parameter counts matching FinSahayakTransformer(cfg)
    (bias=False on all linear layers, RMSNorm/LayerNorm weight-only or weight+bias).
    """
    cfg.validate()
    emb_params = cfg.vocab_size * cfg.d_model
    pos_params = (cfg.context_length * cfg.d_model) if cfg.pos_encoding == "learned" else 0
    head_params = 0 if cfg.tied_embeddings else (cfg.vocab_size * cfg.d_model)

    # Attention: Q, K, V, O projections (all d_model x d_model, bias=False)
    attn_per_layer = 4 * cfg.d_model * cfg.d_model
    # SwiGLU FFN: gate, up, down (3 * d_model * d_ffn, bias=False)
    ffn_per_layer = 3 * cfg.d_model * cfg.d_ffn
    # Norms: 2 per layer + 1 final norm
    norm_mult = 1 if cfg.norm_type == "rmsnorm" else 2
    norm_per_layer = 2 * norm_mult * cfg.d_model
    final_norm = norm_mult * cfg.d_model

    total_attn = cfg.n_layers * attn_per_layer
    total_ffn = cfg.n_layers * ffn_per_layer
    total_norm = cfg.n_layers * norm_per_layer + final_norm
    total = emb_params + pos_params + head_params + total_attn + total_ffn + total_norm

    return {
        "total_params": total,
        "embedding_params": emb_params,
        "positional_params": pos_params,
        "output_head_params": head_params,
        "attention_params": total_attn,
        "ffn_params": total_ffn,
        "norm_params": total_norm,
        "tied_embeddings": cfg.tied_embeddings,
        "fp32_param_mb": round((total * 4) / (1024 ** 2), 2),
        "fp16_param_mb": round((total * 2) / (1024 ** 2), 2),
    }

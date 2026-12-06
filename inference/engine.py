"""Phase 40 local autoregressive inference engine with SHA-256 checkpoint verification."""

from pathlib import Path
from typing import Any, Dict, List, Optional

import torch
import torch.nn.functional as F

from model.config import ModelConfig
from model.transformer import FinSahayakTransformer
from scripts.artifact_hash import verify_sha256_manifest


class InferenceError(RuntimeError):
    """Raised when checkpoint/tokenizer loading or generation fails."""


def load_verified_model_for_inference(
    ckpt_path: Path,
    model_cfg: ModelConfig,
    device: str = "cpu",
) -> FinSahayakTransformer:
    """Verify SHA-256 manifest and load FinSahayakTransformer weights."""
    if not ckpt_path.is_file():
        raise InferenceError(f"Checkpoint not found: {ckpt_path}")
    ver = verify_sha256_manifest(ckpt_path)
    if not ver["valid"]:
        raise InferenceError(f"Checkpoint SHA-256 verification failed: {ver['error']}")

    payload = torch.load(ckpt_path, map_location=device, weights_only=False)
    if payload.get("model_config_sha256") != model_cfg.config_sha256():
        raise InferenceError("Model architecture config mismatch.")

    model = FinSahayakTransformer(model_cfg)
    model.load_state_dict(payload["model_state_dict"])
    model.to(device)
    model.eval()
    return model


@torch.no_grad()
def generate_tokens(
    model: FinSahayakTransformer,
    prompt_ids: List[int],
    max_new_tokens: int = 32,
    temperature: float = 0.0,
    top_k: int = 0,
    top_p: float = 1.0,
    eos_token_id: Optional[int] = None,
    device: str = "cpu",
) -> List[int]:
    """Autoregressive generation with greedy/sampling, top-k, top-p, and max_new_tokens guard."""
    if not prompt_ids:
        raise InferenceError("prompt_ids cannot be empty.")
    if max_new_tokens <= 0:
        return list(prompt_ids)

    idx = torch.tensor([prompt_ids], dtype=torch.long, device=device)
    for _ in range(max_new_tokens):
        idx_cond = idx[:, -model.cfg.context_length :]
        logits, _ = model(idx_cond)
        next_logits = logits[:, -1, :]

        if temperature <= 0.0:
            next_id = torch.argmax(next_logits, dim=-1, keepdim=True)
        else:
            scaled = next_logits / temperature
            if top_k > 0:
                v, _ = torch.topk(scaled, min(top_k, scaled.size(-1)))
                scaled[scaled < v[:, [-1]]] = float("-inf")
            if 0.0 < top_p < 1.0:
                sorted_logits, sorted_indices = torch.sort(scaled, descending=True)
                cum_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                sorted_mask = cum_probs > top_p
                sorted_mask[..., 1:] = sorted_mask[..., :-1].clone()
                sorted_mask[..., 0] = False
                indices_to_remove = sorted_mask.scatter(1, sorted_indices, sorted_mask)
                scaled[indices_to_remove] = float("-inf")
            probs = F.softmax(scaled, dim=-1)
            next_id = torch.multinomial(probs, num_samples=1)

        idx = torch.cat([idx, next_id], dim=1)
        if eos_token_id is not None and int(next_id.item()) == eos_token_id:
            break

    return idx[0].tolist()

"""Atomic checkpointing, SHA-256 verification, and resume compatibility checks."""

import os
import random
from pathlib import Path
from typing import Any, Dict, Optional

import torch

from scripts.artifact_hash import verify_sha256_manifest, write_sha256_manifest
from training.config import TrainingConfig


class CheckpointError(RuntimeError):
    """Raised when checkpoint verification or resume compatibility fails."""


def save_checkpoint(
    ckpt_path: Path,
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    scheduler: Any,
    global_step: int,
    epoch: int,
    cfg: TrainingConfig,
    dataset_fingerprint: str,
    tokenizer_fingerprint: str,
    experiment_id: str,
) -> Path:
    """Atomically save checkpoint and write its .sha256 sidecar manifest."""
    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = ckpt_path.with_suffix(ckpt_path.suffix + ".tmp")

    payload: Dict[str, Any] = {
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "scheduler_state_dict": scheduler.state_dict() if scheduler is not None else None,
        "global_step": global_step,
        "epoch": epoch,
        "rng_state": {
            "python": random.getstate(),
            "torch_cpu": torch.get_rng_state(),
            "torch_cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None,
        },
        "model_config_sha256": cfg.model.config_sha256(),
        "training_config": cfg.to_dict(),
        "dataset_fingerprint": dataset_fingerprint,
        "tokenizer_fingerprint": tokenizer_fingerprint,
        "experiment_id": experiment_id,
    }
    torch.save(payload, tmp_path)
    os.replace(tmp_path, ckpt_path)
    write_sha256_manifest(ckpt_path)
    return ckpt_path


def load_and_verify_checkpoint(
    ckpt_path: Path,
    cfg: TrainingConfig,
    dataset_fingerprint: str,
    tokenizer_fingerprint: str,
    map_location: str | torch.device = "cpu",
) -> Dict[str, Any]:
    """Verify SHA-256 manifest and architecture/dataset/tokenizer compatibility."""
    ver = verify_sha256_manifest(ckpt_path)
    if not ver["valid"]:
        raise CheckpointError(f"Checkpoint integrity check failed: {ver['error']}")

    payload = torch.load(ckpt_path, map_location=map_location, weights_only=False)
    if payload.get("model_config_sha256") != cfg.model.config_sha256():
        raise CheckpointError("Model architecture config mismatch on resume.")
    if payload.get("dataset_fingerprint") != dataset_fingerprint:
        raise CheckpointError("Dataset fingerprint mismatch on resume.")
    if payload.get("tokenizer_fingerprint") != tokenizer_fingerprint:
        raise CheckpointError("Tokenizer fingerprint mismatch on resume.")
    return payload

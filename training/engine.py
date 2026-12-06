"""Modular training engine, evaluation, and local JSONL experiment tracking."""

import json
import math
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import torch

from model.transformer import FinSahayakTransformer
from training.config import TrainingConfig


class LocalExperimentTracker:
    """Lightweight local JSONL experiment tracker."""

    def __init__(self, output_dir: Path, experiment_id: str) -> None:
        self.output_dir = output_dir
        self.experiment_id = experiment_id
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = self.output_dir / "metrics.jsonl"

    def log(self, record: Dict[str, Any]) -> None:
        entry = {
            "experiment_id": self.experiment_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **record,
        }
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")


def set_deterministic_seed(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def build_lr_scheduler(
    optimizer: torch.optim.Optimizer,
    cfg: TrainingConfig,
) -> torch.optim.lr_scheduler.LambdaLR:
    def lr_lambda(step: int) -> float:
        if cfg.warmup_steps > 0 and step < cfg.warmup_steps:
            return float(step + 1) / float(cfg.warmup_steps)
        if cfg.scheduler_name == "constant":
            return 1.0
        progress = min(1.0, float(step - cfg.warmup_steps) / max(1, cfg.max_steps - cfg.warmup_steps))
        if cfg.scheduler_name == "linear":
            return max(0.0, 1.0 - progress)
        return max(0.0, 0.5 * (1.0 + math.cos(math.pi * progress)))

    return torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)


def evaluate_lm(
    model: FinSahayakTransformer,
    batches: List[Tuple[torch.Tensor, torch.Tensor, torch.Tensor]],
    device: torch.device,
) -> Dict[str, Any]:
    """Evaluate causal LM loss and perplexity, excluding -100 padding tokens."""
    model.eval()
    total_loss = 0.0
    total_tokens = 0
    nan_inf = False

    with torch.no_grad():
        for inp, lbl, _ in batches:
            inp, lbl = inp.to(device), lbl.to(device)
            logits, _ = model(inp, labels=None)
            loss_sum = torch.nn.functional.cross_entropy(
                logits.view(-1, model.cfg.vocab_size),
                lbl.view(-1),
                ignore_index=-100,
                reduction="sum",
            )
            valid_tokens = int((lbl != -100).sum().item())
            if not torch.isfinite(loss_sum):
                nan_inf = True
            total_loss += float(loss_sum.item())
            total_tokens += valid_tokens

    avg_loss = (total_loss / total_tokens) if total_tokens > 0 else float("nan")
    ppl = math.exp(avg_loss) if (not nan_inf and math.isfinite(avg_loss) and avg_loss < 20.0) else float("inf")
    model.train()
    return {
        "eval_loss": avg_loss,
        "perplexity": ppl,
        "valid_tokens": total_tokens,
        "nan_inf_detected": nan_inf,
    }


def run_training_steps(
    model: FinSahayakTransformer,
    batches: List[Tuple[torch.Tensor, torch.Tensor, torch.Tensor]],
    cfg: TrainingConfig,
    tracker: Optional[LocalExperimentTracker] = None,
) -> Dict[str, Any]:
    """
    Execute controlled training steps with gradient accumulation, gradient clipping,
    AdamW, LR scheduler, and FP16 AMP / FP32 support.
    """
    cfg.validate()
    set_deterministic_seed(cfg.seed)

    use_cuda = cfg.device == "cuda" and torch.cuda.is_available()
    device = torch.device("cuda:0" if use_cuda else "cpu")
    model = model.to(device)
    model.train()

    optimizer = torch.optim.AdamW(
        model.parameters(), lr=cfg.learning_rate, weight_decay=cfg.weight_decay
    )
    scheduler = build_lr_scheduler(optimizer, cfg)
    use_amp = use_cuda and cfg.precision == "fp16"
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)

    global_step = 0
    micro_step = 0
    last_loss = 0.0
    last_grad_norm = 0.0
    optimizer.zero_grad(set_to_none=True)

    try:
        for inp, lbl, _ in batches:
            if global_step >= cfg.max_steps:
                break
            inp, lbl = inp.to(device), lbl.to(device)
            with torch.amp.autocast("cuda", dtype=torch.float16, enabled=use_amp):
                logits, _ = model(inp, labels=None)
                raw_loss = torch.nn.functional.cross_entropy(
                    logits.view(-1, model.cfg.vocab_size),
                    lbl.view(-1),
                    ignore_index=-100,
                )
                scaled_loss = raw_loss / cfg.grad_accum_steps

            scaler.scale(scaled_loss).backward()
            last_loss = float(raw_loss.item())
            micro_step += 1

            if micro_step % cfg.grad_accum_steps == 0:
                scaler.unscale_(optimizer)
                last_grad_norm = float(
                    torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip).item()
                )
                scaler.step(optimizer)
                scaler.update()
                scheduler.step()
                optimizer.zero_grad(set_to_none=True)
                global_step += 1
                if tracker is not None:
                    tracker.log(
                        {
                            "step": global_step,
                            "train_loss": last_loss,
                            "lr": scheduler.get_last_lr()[0],
                            "grad_norm": last_grad_norm,
                        }
                    )
    except torch.cuda.OutOfMemoryError as exc:
        if use_cuda:
            torch.cuda.empty_cache()
        raise RuntimeError(
            "CUDA OutOfMemoryError: Reduce batch_size or seq_length, or increase grad_accum_steps."
        ) from exc

    return {
        "global_step": global_step,
        "micro_steps": micro_step,
        "last_loss": last_loss,
        "last_grad_norm": last_grad_norm,
        "device": str(device),
        "amp_enabled": use_amp,
    }

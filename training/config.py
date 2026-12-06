"""Validated training configuration for FinSahayakLM V2."""

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Optional

from model.config import ModelConfig


class TrainingConfigError(ValueError):
    """Raised when training configuration is invalid."""


@dataclass
class TrainingConfig:
    model: ModelConfig = field(default_factory=ModelConfig)
    dataset_manifest_path: Optional[str] = None
    tokenizer_artifact_path: Optional[str] = None
    batch_size: int = 4
    seq_length: int = 512
    grad_accum_steps: int = 8
    learning_rate: float = 3e-4
    weight_decay: float = 0.1
    optimizer_name: str = "adamw"
    scheduler_name: str = "cosine"
    warmup_steps: int = 100
    max_steps: int = 1000
    grad_clip: float = 1.0
    precision: str = "fp16"
    checkpoint_freq: int = 200
    eval_freq: int = 100
    log_freq: int = 10
    seed: int = 42
    device: str = "cuda"
    grad_checkpointing: bool = False
    resume_checkpoint: Optional[str] = None
    output_dir: str = "experiments/default_run"

    def validate(self) -> None:
        self.model.validate()
        if self.batch_size <= 0 or self.seq_length <= 0 or self.grad_accum_steps <= 0:
            raise TrainingConfigError("batch_size, seq_length, and grad_accum_steps must be positive.")
        if self.seq_length > self.model.context_length:
            raise TrainingConfigError(
                f"seq_length ({self.seq_length}) exceeds model.context_length ({self.model.context_length})."
            )
        if self.learning_rate <= 0.0 or self.weight_decay < 0.0 or self.grad_clip <= 0.0:
            raise TrainingConfigError("learning_rate and grad_clip must be > 0; weight_decay >= 0.")
        if self.optimizer_name not in {"adamw"}:
            raise TrainingConfigError(f"Unsupported optimizer: '{self.optimizer_name}'")
        if self.scheduler_name not in {"cosine", "linear", "constant"}:
            raise TrainingConfigError(f"Unsupported scheduler: '{self.scheduler_name}'")
        if self.precision not in {"fp32", "fp16", "bf16"}:
            raise TrainingConfigError(f"Unsupported precision: '{self.precision}'")
        if self.max_steps <= 0 or self.warmup_steps < 0:
            raise TrainingConfigError("max_steps must be > 0 and warmup_steps >= 0.")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

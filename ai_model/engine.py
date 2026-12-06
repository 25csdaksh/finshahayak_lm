"""Standalone AI Model Engine independent of backend and frontend."""
from __future__ import annotations

from typing import Any, Dict, Optional

from model.config import ModelConfig, calculate_exact_params


class FinSahayakEngine:
    """Standalone inference facade with strict readiness gating."""

    def __init__(
        self,
        model_path: Optional[str] = None,
        tokenizer_ready: bool = False,
        pretraining_ready: bool = False,
    ) -> None:
        self.model_path = model_path
        self.cfg = ModelConfig()
        self.tokenizer_ready = tokenizer_ready
        self.pretraining_ready = pretraining_ready

    @classmethod
    def from_pretrained(
        cls,
        model_path: Optional[str] = None,
        tokenizer_ready: bool = False,
        pretraining_ready: bool = False,
    ) -> "FinSahayakEngine":
        return cls(
            model_path=model_path,
            tokenizer_ready=tokenizer_ready,
            pretraining_ready=pretraining_ready,
        )

    def health(self) -> Dict[str, Any]:
        return {
            "status": "READY" if (self.tokenizer_ready and self.pretraining_ready) else "NOT_READY",
            "model_params": calculate_exact_params(self.cfg)["total_params"],
            "tokenizer_status": "READY" if self.tokenizer_ready else "TOKENIZER_NOT_READY",
            "pretraining_status": "READY" if self.pretraining_ready else "PRETRAINING_NOT_READY",
            "model_path": self.model_path,
        }

    def generate(self, prompt: str, max_new_tokens: int = 150) -> Dict[str, Any]:
        if not (self.tokenizer_ready and self.pretraining_ready):
            return {
                "status": "MODEL_NOT_READY",
                "text": None,
                "reason": "Tokenizer or pretrained checkpoint is not ready.",
            }
        return {
            "status": "OK",
            "text": f"[Engine ready] Prompt length={len(prompt)}, max_new_tokens={max_new_tokens}",
        }

"""Backend Model Gateway: sole boundary between Backend and AI Model."""
from __future__ import annotations

from typing import Any, Dict

from ai_model.engine import FinSahayakEngine


class ModelGateway:
    """Isolates backend services from AI model internals."""

    def __init__(self, engine: FinSahayakEngine | None = None) -> None:
        self._engine = engine or FinSahayakEngine.from_pretrained()

    def get_model_status(self) -> Dict[str, Any]:
        return self._engine.health()

    def generate(self, prompt: str, max_new_tokens: int = 150) -> Dict[str, Any]:
        return self._engine.generate(prompt=prompt, max_new_tokens=max_new_tokens)

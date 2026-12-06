"""Phase 56: Transparent conversation state, token-budget truncation, and privacy controls."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Dict, List

from safety.guardrails import redact_sensitive_data


@dataclass(frozen=True)
class MessageTurn:
    role: str  # "user" | "assistant" | "system"
    content: str
    token_estimate: int


class ConversationSession:
    """Manages conversation history with opt-in memory, PII redaction, and token budgets."""

    def __init__(
        self,
        session_id: str,
        max_tokens: int = 1024,
        memory_enabled: bool = True,
    ) -> None:
        self.session_id = session_id
        self.max_tokens = max_tokens
        self.memory_enabled = memory_enabled
        self.turns: List[MessageTurn] = []

    def add_turn(self, role: str, content: str) -> None:
        if not self.memory_enabled:
            return
        safe_text = redact_sensitive_data(content)
        est = max(1, len(safe_text.split()))
        self.turns.append(MessageTurn(role=role, content=safe_text, token_estimate=est))
        self._truncate_to_budget()

    def _truncate_to_budget(self) -> None:
        while sum(t.token_estimate for t in self.turns) > self.max_tokens and len(self.turns) > 1:
            self.turns.pop(0)

    def summarize_deterministic(self) -> str:
        """Deterministic rule-based summary fallback (not model-generated)."""
        if not self.turns:
            return "Empty session."
        return f"Deterministic summary: {len(self.turns)} turns recorded; latest='{self.turns[-1].content[:60]}'"

    def reset(self) -> None:
        self.turns.clear()

    def serialize(self) -> str:
        return json.dumps(
            {
                "session_id": self.session_id,
                "memory_enabled": self.memory_enabled,
                "turns": [asdict(t) for t in self.turns],
            },
            indent=2,
        )

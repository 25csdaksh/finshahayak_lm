"""Phase 138: Controlled Training Smoke Test Gate."""
from __future__ import annotations

from typing import Dict


def check_smoke_training_gate(
    approved_records: int,
    tokenizer_ready: bool,
) -> Dict[str, object]:
    """Block smoke training when no eligible approved data exists."""
    if approved_records <= 0:
        return {
            "status": "SMOKE_TRAINING_BLOCKED_NO_ELIGIBLE_DATA",
            "allowed": False,
            "approved_records": approved_records,
            "tokenizer_ready": tokenizer_ready,
        }
    if not tokenizer_ready:
        return {
            "status": "SMOKE_TRAINING_BLOCKED_TOKENIZER_NOT_READY",
            "allowed": False,
            "approved_records": approved_records,
            "tokenizer_ready": tokenizer_ready,
        }
    return {
        "status": "SMOKE_TRAINING_READY",
        "allowed": True,
        "approved_records": approved_records,
        "tokenizer_ready": tokenizer_ready,
    }

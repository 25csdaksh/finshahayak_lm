"""Phase 98: Training Experiment Readiness Gate."""
from __future__ import annotations

from typing import Dict, List

from training.feasibility import estimate_training_feasibility


def evaluate_training_experiment_gate(
    approved_records: int,
    eligible_tokens: int,
    tokenizer_ready: bool,
    model_params: int = 33_497_600,
    min_tokens: int = 100_000,
) -> Dict[str, object]:
    """Gate genuine pretraining experiments on corpus, tokens, and tokenizer readiness."""
    blockers: List[str] = []
    if approved_records <= 0:
        blockers.append("NO_APPROVED_CORPUS_RECORDS")
    if eligible_tokens < min_tokens:
        blockers.append(f"INSUFFICIENT_ELIGIBLE_TOKENS:{eligible_tokens}<{min_tokens}")
    if not tokenizer_ready:
        blockers.append("TOKENIZER_NOT_READY")

    feasibility = estimate_training_feasibility(
        eligible_tokens=eligible_tokens,
        model_params=model_params,
    )

    return {
        "status": "TRAINING_EXPERIMENT_READY" if not blockers else "TRAINING_EXPERIMENT_BLOCKED",
        "approved_records": approved_records,
        "eligible_tokens": eligible_tokens,
        "tokenizer_ready": tokenizer_ready,
        "token_to_param_ratio": feasibility["token_to_param_ratio"],
        "scenario": feasibility["scenario"],
        "blockers": blockers,
    }

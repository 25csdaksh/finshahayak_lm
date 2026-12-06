"""Phase 81: Training Data Feasibility Analysis for FinSahayakLM V2."""
from __future__ import annotations

from typing import Dict


def estimate_training_feasibility(
    eligible_tokens: int,
    model_params: int = 33_497_600,
    measured_tokens_per_s: float = 1825.1,
    epochs: int = 1,
) -> Dict[str, object]:
    """Estimate pretraining feasibility from eligible token count and hardware throughput."""
    if eligible_tokens <= 0:
        return {
            "eligible_tokens": 0,
            "model_params": model_params,
            "token_to_param_ratio": 0.0,
            "scenario": "INSUFFICIENT_DATA",
            "estimated_hours": 0.0,
            "pretraining_feasible": False,
        }

    ratio = eligible_tokens / max(1, model_params)
    total_tokens = eligible_tokens * max(1, epochs)
    est_seconds = total_tokens / max(1.0, measured_tokens_per_s)
    est_hours = est_seconds / 3600.0

    if eligible_tokens < 100_000:
        scenario = "TINY_ENGINEERING_EXPERIMENT"
        feasible = False
    elif eligible_tokens < 5_000_000:
        scenario = "SMALL_DOMAIN_ADAPTATION"
        feasible = True
    else:
        scenario = "RESEARCH_PRETRAINING"
        feasible = True

    return {
        "eligible_tokens": eligible_tokens,
        "model_params": model_params,
        "token_to_param_ratio": round(ratio, 6),
        "scenario": scenario,
        "estimated_hours": round(est_hours, 4),
        "pretraining_feasible": feasible,
    }

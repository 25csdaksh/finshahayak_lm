"""Phase 59: Evaluation-Driven Research & Automatic Regression Analysis."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class EvaluationFailure:
    case_id: str
    category: str
    expected: str
    actual: str
    severity: str  # "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
    human_approved_for_remediation: bool = False


def detect_regressions(
    baseline_metrics: Dict[str, float],
    candidate_metrics: Dict[str, float],
    tolerance: float = 0.01,
) -> Dict[str, object]:
    """Compare candidate metrics against baseline and flag regressions."""
    regressions: List[str] = []
    for k, base_val in baseline_metrics.items():
        if k in candidate_metrics and candidate_metrics[k] < (base_val - tolerance):
            regressions.append(f"{k}: {base_val:.4f} -> {candidate_metrics[k]:.4f}")
    return {
        "regression_detected": len(regressions) > 0,
        "regressions": regressions,
    }

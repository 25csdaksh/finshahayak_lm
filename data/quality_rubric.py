"""Phase 16 configurable finance content quality rubric."""

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class QualityRubricConfig:
    min_passing_score: float = 0.7
    high_risk_keywords: tuple[str, ...] = (
        "guaranteed return",
        "risk-free profit",
        "100% safe investment",
        "double your money",
    )


def evaluate_content_rubric(
    scores: Dict[str, float],
    body_text: str,
    cfg: QualityRubricConfig | None = None,
) -> Dict[str, Any]:
    """
    Compute transparent rubric score and flag high-risk financial claims
    for mandatory human verification.
    """
    rubric = cfg or QualityRubricConfig()
    if not scores:
        return {
            "average_score": "NOT_AVAILABLE",
            "passed": False,
            "high_risk_flags": [],
        }

    avg = round(sum(scores.values()) / len(scores), 4)
    lowered = body_text.lower()
    flags: List[str] = [kw for kw in rubric.high_risk_keywords if kw in lowered]
    passed = (avg >= rubric.min_passing_score) and (len(flags) == 0)
    return {
        "average_score": avg,
        "passed": passed,
        "high_risk_flags": flags,
        "note": "Automated rubric does not replace expert human fact-checking.",
    }

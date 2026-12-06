"""Phase 71-72: Finance Knowledge Evaluation Suite & Baseline Comparison."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence

FINANCE_EVAL_CATEGORIES = (
    "indian_banking_basics",
    "rbi_terminology",
    "upi_digital_payments",
    "financial_literacy",
    "savings_and_deposits",
    "loans_and_interest",
    "emi_concepts",
    "inflation",
    "budgeting",
    "insurance_basics",
    "mutual_fund_concepts",
    "securities_market_basics",
    "fraud_scam_awareness",
    "gujarati_financial_literacy",
    "hindi_financial_literacy",
    "english_financial_literacy",
    "financial_numerical_reasoning",
    "unanswerable_ambiguous",
)


@dataclass(frozen=True)
class EvalItem:
    item_id: str
    category: str
    language: str
    question: str
    expected_answer: str
    eval_type: str  # "factual" | "calculation" | "abstention"
    human_reviewed: bool = False


def evaluate_closed_qa(
    items: Sequence[EvalItem],
    predictions: Dict[str, str],
) -> Dict[str, object]:
    """Compute exact-substring accuracy on human-reviewed evaluation items."""
    reviewed = [it for it in items if it.human_reviewed]
    if not reviewed:
        return {"status": "UNAVAILABLE", "sample_size": 0, "accuracy": None}
    correct = 0
    for it in reviewed:
        pred = predictions.get(it.item_id, "").lower()
        if it.expected_answer.lower() in pred:
            correct += 1
    return {
        "status": "EVALUATED",
        "sample_size": len(reviewed),
        "accuracy": round(correct / len(reviewed), 4),
    }

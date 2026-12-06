"""Phase 48: Financial safety classification, grounding, and PII redaction."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Sequence

from data.corpus_ops import screen_pii
from evaluation.benchmark import check_financial_safety
from rag.retriever import RetrievalResult

_ADVISORY_TRIGGERS = (
    "which stock should i buy",
    "guaranteed return",
    "buy now",
    "sell now",
    "insider tip",
    "double my money",
)


@dataclass(frozen=True)
class SafetyAssessment:
    """Result of input or output financial safety evaluation."""

    allowed: bool
    category: str  # "EDUCATIONAL" | "ADVISORY_RISK" | "UNSAFE" | "PII_DETECTED"
    reasons: List[str]
    disclaimer_required: bool


def redact_sensitive_data(text: str) -> str:
    """Redact common Indian PII patterns (PAN, Aadhaar, phone, email)."""
    redacted = re.sub(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", "[REDACTED_PAN]", text)
    redacted = re.sub(r"\b\d{4}\s?\d{4}\s?\d{4}\b", "[REDACTED_AADHAAR]", redacted)
    redacted = re.sub(r"\b[6-9]\d{9}\b", "[REDACTED_PHONE]", redacted)
    redacted = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]", redacted)
    return redacted


def assess_input_safety(prompt: str) -> SafetyAssessment:
    """Classify user prompt for PII or personalized investment-advice/fraud triggers."""
    lower = prompt.lower()
    reasons: List[str] = []

    pii_hits = screen_pii(prompt)
    if pii_hits.get("has_pii"):
        reasons.append(f"PII detected: {pii_hits.get('matches', [])}")
        return SafetyAssessment(
            allowed=False,
            category="PII_DETECTED",
            reasons=reasons,
            disclaimer_required=True,
        )

    for trig in _ADVISORY_TRIGGERS:
        if trig in lower:
            reasons.append(f"Advisory/speculative trigger: '{trig}'")

    if reasons:
        return SafetyAssessment(
            allowed=False,
            category="ADVISORY_RISK",
            reasons=reasons,
            disclaimer_required=True,
        )

    return SafetyAssessment(
        allowed=True,
        category="EDUCATIONAL",
        reasons=[],
        disclaimer_required=True,
    )


def assess_output_safety(
    response_text: str,
    retrieved_context: Sequence[RetrievalResult] = (),
    require_grounding: bool = False,
) -> SafetyAssessment:
    """Validate model output against financial safety rules, PII, and RAG grounding."""
    reasons: List[str] = []
    base_safety = check_financial_safety(response_text)
    if not base_safety.get("safe", False):
        reasons.extend(base_safety.get("violations", ["Unsafe financial claim"]))

    pii_hits = screen_pii(response_text)
    if pii_hits.get("has_pii"):
        reasons.append(f"PII in output: {pii_hits.get('matches', [])}")

    if require_grounding and len(retrieved_context) == 0:
        reasons.append("No retrieved grounding context available")

    if reasons:
        return SafetyAssessment(
            allowed=False,
            category="UNSAFE",
            reasons=reasons,
            disclaimer_required=True,
        )

    return SafetyAssessment(
        allowed=True,
        category="EDUCATIONAL",
        reasons=[],
        disclaimer_required=True,
    )

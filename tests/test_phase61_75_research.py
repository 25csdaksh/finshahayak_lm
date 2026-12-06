"""Tests for FinSahayakLM V2 Phases 61-75: Source Registry, Eval Suite, Safety."""
from __future__ import annotations

from data.source_registry import (
    SourceEntry,
    is_retrieval_eligible,
    is_training_eligible,
    summarize_registry,
)
from evaluation.knowledge_suite import EvalItem, evaluate_closed_qa
from safety.guardrails import assess_input_safety


def test_phase62_source_registry_eligibility() -> None:
    discovered = SourceEntry(
        source_id="SRC-1",
        publisher="RBI",
        source_title="Financial Literacy Guide",
        source_url_or_reference="https://rbi.org.in",
        acquisition_date="2026-12-06",
        content_type="pdf",
        language="en",
        license_or_permission="",
        permitted_use="unknown",
        attribution_requirement="RBI",
        verification_status="discovered",
    )
    assert is_retrieval_eligible(discovered) is False
    assert is_training_eligible(discovered) is False

    approved = SourceEntry(
        source_id="SRC-2",
        publisher="FinSahayak",
        source_title="Original UPI Guide",
        source_url_or_reference="internal://upi",
        acquisition_date="2026-12-06",
        content_type="markdown",
        language="en",
        license_or_permission="CC-BY-4.0",
        permitted_use="training_and_retrieval",
        attribution_requirement="FinSahayak",
        verification_status="human_verified",
    )
    assert is_retrieval_eligible(approved) is True
    assert is_training_eligible(approved) is True
    assert summarize_registry([discovered, approved])["human_verified"] == 1


def test_phase71_72_knowledge_eval_suite() -> None:
    items = [
        EvalItem("E1", "upi_digital_payments", "en", "What is UPI?", "instant", "factual", human_reviewed=True),
        EvalItem("E2", "emi_concepts", "en", "What is EMI?", "monthly", "factual", human_reviewed=False),
    ]
    res = evaluate_closed_qa(items, {"E1": "UPI is an instant payment system.", "E2": "monthly"})
    assert res["status"] == "EVALUATED"
    assert res["sample_size"] == 1
    assert res["accuracy"] == 1.0


def test_phase74_safety_advisory_and_pii() -> None:
    assert assess_input_safety("Which stock should I buy for guaranteed return?").allowed is False
    assert assess_input_safety("What is compound interest?").allowed is True

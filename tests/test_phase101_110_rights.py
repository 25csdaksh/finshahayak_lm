"""Tests for FinSahayakLM V2 Phases 101-110: Rights Verification & Per-Use Eligibility."""
from __future__ import annotations

from data.source_registry import (
    RightsEvidence,
    SourceEntry,
    evaluate_per_use_eligibility,
)
from training.readiness_gate import evaluate_training_experiment_gate


def _sample_entry(status: str = "discovered") -> SourceEntry:
    return SourceEntry(
        source_id="SRC-RBI-001",
        publisher="RBI",
        source_title="Financial Education Booklet",
        source_url_or_reference="https://rbi.org.in/commonperson",
        acquisition_date="2026-12-06",
        content_type="pdf",
        language="en",
        license_or_permission="",
        permitted_use="unknown",
        attribution_requirement="RBI",
        verification_status=status,
    )


def test_public_url_and_unknown_license_block_training() -> None:
    entry = _sample_entry("discovered")
    decisions = evaluate_per_use_eligibility(entry, evidence=None)
    assert decisions["model_training"].allowed is False
    assert decisions["redistribution"].allowed is False

    unknown_ev = RightsEvidence(source_id="SRC-RBI-001", rights_status="UNKNOWN")
    dec2 = evaluate_per_use_eligibility(entry, evidence=unknown_ev)
    assert dec2["model_training"].allowed is False


def test_retrieval_only_does_not_authorize_training() -> None:
    entry = _sample_entry("approved_for_retrieval")
    ev = RightsEvidence(
        source_id="SRC-RBI-001",
        rights_status="RETRIEVAL_ALLOWED",
        evidence_ref="https://rbi.org.in/terms",
        human_verified=True,
        allow_retrieval=True,
        allow_training=False,
    )
    dec = evaluate_per_use_eligibility(entry, evidence=ev)
    assert dec["retrieval_rag"].allowed is True
    assert dec["model_training"].allowed is False
    assert dec["redistribution"].allowed is False
    assert dec["commercial_deployment"].allowed is False


def test_expired_permission_blocks_all_uses() -> None:
    entry = _sample_entry("approved_for_training")
    ev = RightsEvidence(
        source_id="SRC-RBI-001",
        rights_status="TRAINING_ALLOWED",
        evidence_ref="license-doc-1",
        human_verified=True,
        expiration_date="2025-01-01",
        allow_training=True,
        allow_retrieval=True,
    )
    dec = evaluate_per_use_eligibility(entry, evidence=ev, as_of_date="2026-12-06")
    assert dec["model_training"].allowed is False
    assert dec["retrieval_rag"].allowed is False
    assert "EXPIRED:2025-01-01" in dec["model_training"].reasons


def test_empty_corpus_keeps_readiness_blocked() -> None:
    gate = evaluate_training_experiment_gate(approved_records=0, eligible_tokens=0, tokenizer_ready=False)
    assert gate["status"] == "TRAINING_EXPERIMENT_BLOCKED"

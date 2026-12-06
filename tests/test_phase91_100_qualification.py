"""Tests for FinSahayakLM V2 Phases 91-100: Training Experiment Readiness Gate."""
from __future__ import annotations

from training.readiness_gate import evaluate_training_experiment_gate


def test_phase98_training_experiment_gate_blocked_and_ready() -> None:
    blocked_empty = evaluate_training_experiment_gate(
        approved_records=0, eligible_tokens=0, tokenizer_ready=False
    )
    assert blocked_empty["status"] == "TRAINING_EXPERIMENT_BLOCKED"
    assert "NO_APPROVED_CORPUS_RECORDS" in blocked_empty["blockers"]
    assert "TOKENIZER_NOT_READY" in blocked_empty["blockers"]

    blocked_tok = evaluate_training_experiment_gate(
        approved_records=200, eligible_tokens=150_000, tokenizer_ready=False
    )
    assert blocked_tok["status"] == "TRAINING_EXPERIMENT_BLOCKED"
    assert blocked_tok["blockers"] == ["TOKENIZER_NOT_READY"]

    ready = evaluate_training_experiment_gate(
        approved_records=200, eligible_tokens=150_000, tokenizer_ready=True
    )
    assert ready["status"] == "TRAINING_EXPERIMENT_READY"
    assert ready["blockers"] == []

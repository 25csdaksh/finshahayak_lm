"""Tests for FinSahayakLM V2 Phases 131-160: Model Registry & Smoke Gate."""
from __future__ import annotations

from ai_model.registry import ModelRegistryEntry, can_promote_to_released
from training.smoke_gate import check_smoke_training_gate


def test_phase138_smoke_training_blocked_without_data() -> None:
    res = check_smoke_training_gate(approved_records=0, tokenizer_ready=False)
    assert res["status"] == "SMOKE_TRAINING_BLOCKED_NO_ELIGIBLE_DATA"
    assert res["allowed"] is False


def test_phase141_model_registry_release_gate() -> None:
    untrained = ModelRegistryEntry(
        model_id="finsahayak-v2-33m",
        version="0.1.0",
        exact_params=33_497_600,
        tokenizer_version="NOT_READY",
        dataset_manifest_hash="",
        lifecycle_status="UNTRAINED",
    )
    promo = can_promote_to_released(untrained, evaluation_passed=True)
    assert promo["allowed"] is False
    assert "CANNOT_RELEASE_FROM_STATUS:UNTRAINED" in promo["reason"]

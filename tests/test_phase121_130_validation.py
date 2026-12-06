"""Tests for FinSahayakLM V2 Phases 121-130: Architecture, Causal Masking, Compatibility."""
from __future__ import annotations

import torch

from model.config import ModelConfig, calculate_exact_params
from model.transformer import FinSahayakTransformer
from training.readiness_gate import evaluate_training_experiment_gate


def test_phase121_exact_parameter_count() -> None:
    cfg = ModelConfig()
    model = FinSahayakTransformer(cfg)
    actual = sum(p.numel() for p in model.parameters())
    expected = calculate_exact_params(cfg)["total_params"]
    assert actual == expected == 33_497_600


def test_phase122_causal_masking_no_future_leakage() -> None:
    torch.manual_seed(42)
    cfg = ModelConfig(n_layers=2, d_model=64, n_heads=4, d_ffn=128, vocab_size=256)
    model = FinSahayakTransformer(cfg).eval()

    x1 = torch.tensor([[10, 20, 30, 40, 50]], dtype=torch.long)
    x2 = torch.tensor([[10, 20, 30, 99, 123]], dtype=torch.long)

    with torch.no_grad():
        logits1, _ = model(x1)
        logits2, _ = model(x2)

    # Positions 0, 1, 2 must be identical because tokens 3 and 4 are in the future
    assert torch.allclose(logits1[:, :3, :], logits2[:, :3, :], atol=1e-5)


def test_phase125_tokenizer_qualification_blocked_by_data() -> None:
    gate = evaluate_training_experiment_gate(
        approved_records=0, eligible_tokens=0, tokenizer_ready=False
    )
    assert gate["status"] == "TRAINING_EXPERIMENT_BLOCKED"
    assert "TOKENIZER_NOT_READY" in gate["blockers"]
    assert "NO_APPROVED_CORPUS_RECORDS" in gate["blockers"]

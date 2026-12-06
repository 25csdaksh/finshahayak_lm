"""Tests for FinSahayakLM V2 Phases 76-90: Feasibility, Numerical Reliability, Safety."""
from __future__ import annotations

from evaluation.multilingual import check_language_adherence, check_numeric_consistency
from tools.calculators import compound_interest, emi_calculator, format_inr, simple_interest
from training.feasibility import estimate_training_feasibility


def test_phase81_training_feasibility() -> None:
    empty = estimate_training_feasibility(0)
    assert empty["scenario"] == "INSUFFICIENT_DATA"
    assert empty["pretraining_feasible"] is False

    tiny = estimate_training_feasibility(50_000)
    assert tiny["scenario"] == "TINY_ENGINEERING_EXPERIMENT"
    assert tiny["pretraining_feasible"] is False

    adapt = estimate_training_feasibility(1_000_000)
    assert adapt["scenario"] == "SMALL_DOMAIN_ADAPTATION"
    assert adapt["pretraining_feasible"] is True


def test_phase88_indian_finance_numerical_reliability() -> None:
    assert simple_interest(50000, 7.5, 2)["interest"] == 7500.0
    assert compound_interest(10000, 10, 2, compounds_per_year=1)["total_amount"] == 12100.0
    assert emi_calculator(240000, 0, 24)["emi"] == 10000.0
    assert format_inr(123456.78) == "INR 123,456.78"


def test_phase89_multilingual_numeric_grounding() -> None:
    assert check_language_adherence("યૂપીઆઈ ત્વરિત ચુકવણી છે.", "gu")["passed"] is True
    assert check_language_adherence("यूपीआई त्वरित भुगतान है।", "hi")["passed"] is True
    assert check_numeric_consistency("EMI is INR 10,000.", "EMI is INR 10,000.")["consistent"] is True

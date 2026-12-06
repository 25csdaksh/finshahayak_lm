"""Phase 57: Deterministic Decimal financial calculators with strict input bounds."""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Dict


def _dec(val: float | int | str, name: str, min_v: float = 0.0, max_v: float = 1e12) -> Decimal:
    d = Decimal(str(val))
    if d < Decimal(str(min_v)) or d > Decimal(str(max_v)):
        raise ValueError(f"{name} out of bounds [{min_v}, {max_v}]: {val}")
    return d


def _round2(d: Decimal) -> float:
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def format_inr(amount: float) -> str:
    return f"INR {amount:,.2f}"


def simple_interest(principal: float, rate_pct: float, years: float) -> Dict[str, float]:
    p = _dec(principal, "principal", 0.0, 1e11)
    r = _dec(rate_pct, "rate_pct", 0.0, 100.0)
    t = _dec(years, "years", 0.0, 100.0)
    si = (p * r * t) / Decimal("100")
    return {"principal": _round2(p), "interest": _round2(si), "total_amount": _round2(p + si)}


def compound_interest(
    principal: float, rate_pct: float, years: float, compounds_per_year: int = 1
) -> Dict[str, float]:
    p = _dec(principal, "principal", 0.0, 1e11)
    r = _dec(rate_pct, "rate_pct", 0.0, 100.0) / Decimal("100")
    t = _dec(years, "years", 0.0, 100.0)
    n = int(_dec(compounds_per_year, "compounds_per_year", 1, 365))
    amount = p * ((Decimal("1") + r / Decimal(n)) ** (Decimal(n) * t))
    return {"principal": _round2(p), "interest": _round2(amount - p), "total_amount": _round2(amount)}


def emi_calculator(principal: float, annual_rate_pct: float, months: int) -> Dict[str, float]:
    p = _dec(principal, "principal", 1.0, 1e11)
    m = int(_dec(months, "months", 1, 600))
    monthly_r = _dec(annual_rate_pct, "annual_rate_pct", 0.0, 100.0) / Decimal("1200")
    if monthly_r == 0:
        emi = p / Decimal(m)
    else:
        factor = (Decimal("1") + monthly_r) ** m
        emi = (p * monthly_r * factor) / (factor - Decimal("1"))
    total = emi * Decimal(m)
    return {"emi": _round2(emi), "total_payment": _round2(total), "total_interest": _round2(total - p)}


def budget_calculator(income: float, needs: float, wants: float, savings: float) -> Dict[str, object]:
    inc = _dec(income, "income", 1.0, 1e11)
    n = _dec(needs, "needs", 0.0, 1e11)
    w = _dec(wants, "wants", 0.0, 1e11)
    s = _dec(savings, "savings", 0.0, 1e11)
    total = n + w + s
    return {
        "income": _round2(inc),
        "allocated": _round2(total),
        "remaining": _round2(inc - total),
        "savings_rate_pct": _round2((s / inc) * Decimal("100")),
    }


def inflation_calculator(amount: float, inflation_pct: float, years: float) -> Dict[str, float]:
    a = _dec(amount, "amount", 0.0, 1e11)
    r = _dec(inflation_pct, "inflation_pct", 0.0, 100.0) / Decimal("100")
    t = _dec(years, "years", 0.0, 100.0)
    future_cost = a * ((Decimal("1") + r) ** t)
    return {"present_amount": _round2(a), "future_equivalent": _round2(future_cost)}


def percentage_calculator(part: float, whole: float) -> Dict[str, float]:
    p = _dec(part, "part", -1e11, 1e11)
    w = _dec(whole, "whole", 1e-9, 1e11)
    return {"percentage": _round2((p / w) * Decimal("100"))}

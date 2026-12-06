"""Tests for FinSahayakLM V2 Modular Platform (AI Model, Backend Gateway, /api/v1/)."""
from __future__ import annotations

from ai_model.engine import FinSahayakEngine
from backend.app import handle_api_request
from backend.model_gateway import ModelGateway


def test_ai_model_standalone_engine() -> None:
    engine = FinSahayakEngine.from_pretrained()
    health = engine.health()
    assert health["status"] == "NOT_READY"
    assert health["model_params"] == 33497600
    assert health["tokenizer_status"] == "TOKENIZER_NOT_READY"
    assert health["pretraining_status"] == "PRETRAINING_NOT_READY"

    gen = engine.generate("Explain compound interest")
    assert gen["status"] == "MODEL_NOT_READY"
    assert gen["text"] is None


def test_backend_model_gateway_and_v1_endpoints() -> None:
    gw = ModelGateway()
    assert gw.get_model_status()["status"] == "NOT_READY"
    assert gw.generate("Hello")["status"] == "MODEL_NOT_READY"

    assert handle_api_request("/api/v1/health")["tokenizer_status"] == "TOKENIZER_NOT_READY"
    assert handle_api_request("/api/v1/models")["model_params"] == 33497600
    assert handle_api_request("/api/v1/chat", {"query": "What is UPI?"})["status"] == "MODEL_NOT_READY"
    assert handle_api_request("/api/v1/finance/emi", {"principal": 120000, "annual_rate_pct": 0, "months": 12})["emi"] == 10000.0

"""Integration and unit tests for FinSahayakLM V2 Phases 51-60."""
from __future__ import annotations

import torch

from backend.app import handle_api_request
from conversation.engine import ConversationSession
from data.quality_intelligence import AuthoringRecord, detect_duplicate_contents, score_record_quality
from evaluation.regression import detect_regressions
from inference.optimization import apply_dynamic_quantization_cpu, benchmark_forward_latency
from knowledge_graph.graph import Entity, FinanceKnowledgeGraph, Relationship
from model.config import ModelConfig
from model.transformer import FinSahayakTransformer
from orchestration.pipeline import OrchestrationRequest, Orchestrator
from rag.hybrid import HybridRetriever, evaluate_retrieval_metrics
from rag.retriever import DocumentChunk
from tools.calculators import (
    budget_calculator,
    compound_interest,
    emi_calculator,
    inflation_calculator,
    percentage_calculator,
    simple_interest,
)
from training.adaptation import LoRAConfig, LoRALinear, count_trainable_parameters


def test_phase51_orchestration_gates_and_safety() -> None:
    chunks = [DocumentChunk("C1", "SRC-1", "UPI", "UPI enables instant bank transfers.")]
    orch = Orchestrator(model_ready=False)
    res = orch.run(OrchestrationRequest(query="What is UPI?"))
    assert res.status == "MODEL_NOT_READY"
    assert res.intent == "EDUCATION"
    assert res.language == "en"

    blocked = orch.run(OrchestrationRequest(query="Which stock should I buy for guaranteed return?"))
    assert blocked.status == "BLOCKED_BY_SAFETY"


def test_phase52_hybrid_retrieval_and_metrics() -> None:
    chunks = [
        DocumentChunk("C1", "S1", "Repo Rate", "RBI repo rate controls bank borrowing costs."),
        DocumentChunk("C2", "S2", "SIP", "Systematic Investment Plan invests monthly in mutual funds."),
    ]
    hybrid = HybridRetriever(chunks)
    hits = hybrid.retrieve("RBI repo rate", top_k=2)
    assert len(hits) >= 1
    assert hits[0].chunk.chunk_id == "C1"
    metrics = evaluate_retrieval_metrics([h.chunk.chunk_id for h in hits], {"C1"}, k=2)
    assert metrics["mrr"] == 1.0
    assert metrics["recall_at_k"] == 1.0


def test_phase53_data_quality_and_duplicates() -> None:
    r1 = AuthoringRecord("R1", "Concept", "UPI", "en", "UPI is an instant payment system.", ai_assisted=True)
    r2 = AuthoringRecord("R2", "Concept", "UPI", "en", "UPI is an instant payment system.", ai_assisted=True)
    q = score_record_quality(r1)
    assert "MISSING_SOURCE_EVIDENCE" in q["flags"]
    assert q["export_eligible"] is False
    assert detect_duplicate_contents([r1, r2]) == ["R2"]


def test_phase54_knowledge_graph() -> None:
    kg = FinanceKnowledgeGraph()
    kg.add_entity(Entity("UPI", "Unified Payments Interface", "Product"))
    kg.add_entity(Entity("NPCI", "National Payments Corporation of India", "Institution"))
    kg.add_relationship(Relationship("UPI", "NPCI", "REGULATED_BY", "NPCI docs", verified=True))
    assert len(kg.query_neighbors("UPI", verified_only=True)) == 1


def test_phase55_lora_adaptation_and_param_counts() -> None:
    base = torch.nn.Linear(64, 64)
    lora = LoRALinear(base, LoRAConfig(rank=4, alpha=8.0))
    counts = count_trainable_parameters(lora)
    assert counts["trainable_params"] == (4 * 64 + 64 * 4)
    assert counts["frozen_params"] == (64 * 64 + 64)


def test_phase56_conversation_session_privacy_and_budget() -> None:
    sess = ConversationSession("s1", max_tokens=10, memory_enabled=True)
    sess.add_turn("user", "My PAN is ABCDE1234F")
    assert "[REDACTED_PAN]" in sess.turns[0].content
    assert "Deterministic summary" in sess.summarize_deterministic()
    sess.reset()
    assert len(sess.turns) == 0


def test_phase57_financial_calculators() -> None:
    assert simple_interest(10000, 10, 2)["interest"] == 2000.0
    assert compound_interest(10000, 10, 2)["total_amount"] == 12100.0
    assert emi_calculator(120000, 0, 12)["emi"] == 10000.0
    assert budget_calculator(10000, 5000, 3000, 2000)["savings_rate_pct"] == 20.0
    assert inflation_calculator(1000, 10, 1)["future_equivalent"] == 1100.0
    assert percentage_calculator(25, 200)["percentage"] == 12.5


def test_phase58_dynamic_quantization_cpu() -> None:
    cfg = ModelConfig(n_layers=2, d_model=64, n_heads=4, d_ffn=128, vocab_size=256)
    model = FinSahayakTransformer(cfg)
    q_model = apply_dynamic_quantization_cpu(model)
    x = torch.randint(0, 256, (1, 8))
    stats = benchmark_forward_latency(q_model, x, runs=2)
    assert stats["avg_latency_ms"] >= 0.0


def test_phase59_regression_detection() -> None:
    res = detect_regressions({"accuracy": 0.85}, {"accuracy": 0.70}, tolerance=0.02)
    assert res["regression_detected"] is True


def test_phase60_local_api_handler() -> None:
    assert handle_api_request("/health")["tokenizer_status"] == "TOKENIZER_NOT_READY"
    chat = handle_api_request("/chat", {"query": "What is SIP?"})
    assert chat["status"] == "MODEL_NOT_READY"
    emi = handle_api_request("/tools/emi", {"principal": 120000, "annual_rate_pct": 0, "months": 12})
    assert emi["emi"] == 10000.0

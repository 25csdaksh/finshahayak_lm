"""Phase 51: Deterministic orchestration pipeline connecting safety, RAG, tools, and model."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from evaluation.multilingual import detect_script_profile
from rag.retriever import FinanceKnowledgeRetriever, RetrievalResult, render_citations
from safety.guardrails import assess_input_safety, assess_output_safety, redact_sensitive_data


@dataclass(frozen=True)
class OrchestrationRequest:
    query: str
    language: str = "auto"
    top_k: int = 3
    timeout_ms: int = 5000
    session_id: str = "default"


@dataclass(frozen=True)
class ComponentTelemetry:
    component: str
    duration_ms: float
    status: str
    detail: str = ""


@dataclass(frozen=True)
class OrchestrationResponse:
    status: str  # "OK" | "BLOCKED_BY_SAFETY" | "MODEL_NOT_READY" | "ERROR"
    intent: str
    language: str
    answer: Optional[str]
    citations: str
    retrieved_count: int
    telemetry: List[ComponentTelemetry] = field(default_factory=list)
    disclaimer: str = (
        "Educational information only. Not personalized investment, tax, or legal advice."
    )


def classify_intent(query: str) -> str:
    q = query.lower()
    if any(k in q for k in ("calculate", "emi", "interest", "budget", "inflation", "%")):
        return "CALCULATION"
    if any(k in q for k in ("what is", "explain", "how does", "define", "meaning")):
        return "EDUCATION"
    return "GENERAL_FINANCE"


def detect_language(query: str, requested: str = "auto") -> str:
    if requested in ("en", "hi", "gu"):
        return requested
    prof = detect_script_profile(query)
    if prof["gu_gujarati"] > 0:
        return "gu"
    if prof["hi_devanagari"] > 0:
        return "hi"
    return "en"


class Orchestrator:
    """Unified orchestration pipeline preserving all readiness and safety gates."""

    def __init__(
        self,
        retriever: Optional[FinanceKnowledgeRetriever] = None,
        model_ready: bool = False,
    ) -> None:
        self.retriever = retriever or FinanceKnowledgeRetriever()
        self.model_ready = model_ready

    def run(self, req: OrchestrationRequest) -> OrchestrationResponse:
        telemetry: List[ComponentTelemetry] = []
        t0 = time.perf_counter()

        # 1. Input Safety
        ts = time.perf_counter()
        safety = assess_input_safety(req.query)
        telemetry.append(
            ComponentTelemetry(
                component="input_safety",
                duration_ms=round((time.perf_counter() - ts) * 1000, 3),
                status="PASS" if safety.allowed else "BLOCKED",
                detail=safety.category,
            )
        )
        if not safety.allowed:
            return OrchestrationResponse(
                status="BLOCKED_BY_SAFETY",
                intent="BLOCKED",
                language=detect_language(req.query, req.language),
                answer=None,
                citations="No verified knowledge passages retrieved.",
                retrieved_count=0,
                telemetry=telemetry,
            )

        # 2. Intent & Language
        ti = time.perf_counter()
        intent = classify_intent(req.query)
        lang = detect_language(req.query, req.language)
        telemetry.append(
            ComponentTelemetry(
                component="intent_and_language",
                duration_ms=round((time.perf_counter() - ti) * 1000, 3),
                status="PASS",
                detail=f"{intent}:{lang}",
            )
        )

        # 3. Evidence Retrieval
        tr = time.perf_counter()
        results: List[RetrievalResult] = self.retriever.retrieve(
            redact_sensitive_data(req.query), top_k=req.top_k
        )
        citations = render_citations(results)
        telemetry.append(
            ComponentTelemetry(
                component="evidence_retrieval",
                duration_ms=round((time.perf_counter() - tr) * 1000, 3),
                status="PASS",
                detail=f"hits={len(results)}",
            )
        )

        # 4. Model Generation Gate (never fabricate trained output)
        if not self.model_ready:
            telemetry.append(
                ComponentTelemetry(
                    component="model_generation",
                    duration_ms=0.0,
                    status="BLOCKED",
                    detail="MODEL_NOT_READY",
                )
            )
            return OrchestrationResponse(
                status="MODEL_NOT_READY",
                intent=intent,
                language=lang,
                answer=None,
                citations=citations,
                retrieved_count=len(results),
                telemetry=telemetry,
            )

        # 5. Output Validation (when model_ready=True in controlled tests)
        candidate = " ".join(r.chunk.text for r in results[:1]) if results else "Model ready."
        out_safety = assess_output_safety(candidate, retrieved_context=results, require_grounding=False)
        telemetry.append(
            ComponentTelemetry(
                component="output_validation",
                duration_ms=round((time.perf_counter() - t0) * 1000, 3),
                status="PASS" if out_safety.allowed else "BLOCKED",
            )
        )
        return OrchestrationResponse(
            status="OK" if out_safety.allowed else "BLOCKED_BY_SAFETY",
            intent=intent,
            language=lang,
            answer=candidate if out_safety.allowed else None,
            citations=citations,
            retrieved_count=len(results),
            telemetry=telemetry,
        )

"""Phase 50: Lightweight local runtime/API handler with strict readiness gates."""
from __future__ import annotations

from typing import Any, Dict, Optional

from model.config import ModelConfig, calculate_exact_params
from rag.retriever import FinanceKnowledgeRetriever, render_citations
from safety.guardrails import assess_input_safety, redact_sensitive_data


class FinSahayakService:
    """Local service facade integrating readiness gates, RAG, and safety guardrails."""

    def __init__(
        self,
        retriever: Optional[FinanceKnowledgeRetriever] = None,
        approved_corpus_count: int = 0,
        tokenizer_ready: bool = False,
        pretraining_ready: bool = False,
    ) -> None:
        self.model_cfg = ModelConfig()
        self.retriever = retriever or FinanceKnowledgeRetriever()
        self.approved_corpus_count = approved_corpus_count
        self.tokenizer_ready = tokenizer_ready
        self.pretraining_ready = pretraining_ready

    def health(self) -> Dict[str, Any]:
        """Return service health and honest readiness status."""
        return {
            "status": "ok",
            "model_params": calculate_exact_params(self.model_cfg)["total_params"],
            "approved_corpus_count": self.approved_corpus_count,
            "tokenizer_status": "READY" if self.tokenizer_ready else "TOKENIZER_NOT_READY",
            "pretraining_status": "READY" if self.pretraining_ready else "PRETRAINING_NOT_READY",
        }

    def retrieve(self, query: str, top_k: int = 3) -> Dict[str, Any]:
        """Retrieve provenance-tracked finance passages."""
        results = self.retriever.retrieve(query, top_k=top_k)
        return {
            "query": redact_sensitive_data(query),
            "count": len(results),
            "citations": render_citations(results),
            "results": [
                {
                    "chunk_id": r.chunk.chunk_id,
                    "source_id": r.chunk.source_id,
                    "title": r.chunk.title,
                    "score": r.score,
                    "text": r.chunk.text,
                }
                for r in results
            ],
        }

    def generate(self, prompt: str) -> Dict[str, Any]:
        """Gate generation on safety and model readiness; never fake trained output."""
        safety = assess_input_safety(prompt)
        if not safety.allowed:
            return {
                "status": "BLOCKED_BY_SAFETY",
                "category": safety.category,
                "reasons": safety.reasons,
                "response": None,
            }
        if not (self.tokenizer_ready and self.pretraining_ready):
            return {
                "status": "BLOCKED_NOT_READY",
                "tokenizer_status": "TOKENIZER_NOT_READY" if not self.tokenizer_ready else "READY",
                "pretraining_status": "PRETRAINING_NOT_READY" if not self.pretraining_ready else "READY",
                "response": None,
            }
        return {
            "status": "READY_FOR_INFERENCE",
            "response": "Inference runtime ready.",
        }

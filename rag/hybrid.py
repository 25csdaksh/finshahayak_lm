"""Phase 52: Multilingual Hybrid Retrieval (TF-IDF + BM25) & Retrieval Metrics."""
from __future__ import annotations

import math
from collections import Counter
from typing import Dict, List, Sequence, Set

from rag.retriever import (
    DocumentChunk,
    FinanceKnowledgeRetriever,
    RetrievalResult,
    _tokenize,
)


class BM25Retriever:
    """Pure-Python BM25 retriever with provenance and language metadata."""

    def __init__(
        self, chunks: Sequence[DocumentChunk] = (), k1: float = 1.5, b: float = 0.75
    ) -> None:
        self._chunks = list(chunks)
        self.k1 = k1
        self.b = b
        self._doc_freqs: List[Counter[str]] = []
        self._doc_lens: List[int] = []
        self._idf: Dict[str, float] = {}
        self._avgdl = 0.0
        self._build()

    def _build(self) -> None:
        n = len(self._chunks)
        if n == 0:
            return
        df: Counter[str] = Counter()
        for ch in self._chunks:
            toks = _tokenize(ch.text + " " + ch.title)
            self._doc_freqs.append(Counter(toks))
            self._doc_lens.append(len(toks))
            df.update(set(toks))
        self._avgdl = sum(self._doc_lens) / max(1, n)
        self._idf = {
            t: math.log((n - f + 0.5) / (f + 0.5) + 1.0) for t, f in df.items()
        }

    def retrieve(
        self, query: str, top_k: int = 3, min_score: float = 0.01
    ) -> List[RetrievalResult]:
        if not self._chunks or not query.strip():
            return []
        q_toks = _tokenize(query)
        results: List[RetrievalResult] = []
        for ch, tf_map, dl in zip(self._chunks, self._doc_freqs, self._doc_lens):
            score = 0.0
            for t in q_toks:
                if t not in tf_map:
                    continue
                f = tf_map[t]
                idf = self._idf.get(t, 0.0)
                denom = f + self.k1 * (1.0 - self.b + self.b * (dl / max(1.0, self._avgdl)))
                score += idf * ((f * (self.k1 + 1.0)) / max(1e-9, denom))
            if score >= min_score:
                results.append(RetrievalResult(chunk=ch, score=round(score, 6)))
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]


class HybridRetriever:
    """Combines TF-IDF and BM25 scores with duplicate chunk suppression."""

    def __init__(
        self, chunks: Sequence[DocumentChunk] = (), tfidf_weight: float = 0.5
    ) -> None:
        self.tfidf = FinanceKnowledgeRetriever(chunks)
        self.bm25 = BM25Retriever(chunks)
        self.tfidf_weight = tfidf_weight

    def retrieve(
        self, query: str, top_k: int = 3, min_score: float = 0.02
    ) -> List[RetrievalResult]:
        t_hits = {r.chunk.chunk_id: r for r in self.tfidf.retrieve(query, top_k=top_k * 2, min_score=0.0)}
        b_hits = {r.chunk.chunk_id: r for r in self.bm25.retrieve(query, top_k=top_k * 2, min_score=0.0)}
        max_b = max((r.score for r in b_hits.values()), default=1.0) or 1.0

        combined: List[RetrievalResult] = []
        seen: Set[str] = set()
        for cid in set(t_hits) | set(b_hits):
            if cid in seen:
                continue
            seen.add(cid)
            t_score = t_hits[cid].score if cid in t_hits else 0.0
            b_score = (b_hits[cid].score / max_b) if cid in b_hits else 0.0
            score = self.tfidf_weight * t_score + (1.0 - self.tfidf_weight) * b_score
            if score >= min_score:
                chunk = t_hits[cid].chunk if cid in t_hits else b_hits[cid].chunk
                combined.append(RetrievalResult(chunk=chunk, score=round(score, 6)))
        combined.sort(key=lambda r: r.score, reverse=True)
        return combined[:top_k]


def evaluate_retrieval_metrics(
    retrieved_ids: Sequence[str], relevant_ids: Set[str], k: int = 3
) -> Dict[str, float]:
    """Compute Precision@k, Recall@k, and MRR for a single query."""
    top = list(retrieved_ids[:k])
    hits = sum(1 for cid in top if cid in relevant_ids)
    precision = hits / max(1, len(top))
    recall = hits / max(1, len(relevant_ids)) if relevant_ids else 0.0
    mrr = 0.0
    for idx, cid in enumerate(top, start=1):
        if cid in relevant_ids:
            mrr = 1.0 / idx
            break
    return {
        "precision_at_k": round(precision, 4),
        "recall_at_k": round(recall, 4),
        "mrr": round(mrr, 4),
    }

"""Phase 46: Provenance-tracked chunking and deterministic TF-IDF retrieval."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Sequence

_TOKEN_RE = re.compile(r"[a-zA-Z0-9\u0900-\u097F\u0A80-\u0AFF]+")


@dataclass(frozen=True)
class DocumentChunk:
    """A chunked finance knowledge passage with provenance metadata."""

    chunk_id: str
    source_id: str
    title: str
    text: str
    language: str = "en"
    rights_status: str = "PENDING_OWNER_REVIEW"


@dataclass(frozen=True)
class RetrievalResult:
    """A single retrieved chunk with its similarity score."""

    chunk: DocumentChunk
    score: float


def _tokenize(text: str) -> List[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text)]


def chunk_text(
    text: str,
    source_id: str,
    title: str,
    language: str = "en",
    rights_status: str = "PENDING_OWNER_REVIEW",
    chunk_size: int = 80,
    overlap: int = 16,
) -> List[DocumentChunk]:
    """Split text into overlapping word-window chunks preserving provenance."""
    words = text.split()
    if not words:
        return []
    step = max(1, chunk_size - overlap)
    chunks: List[DocumentChunk] = []
    for idx, start in enumerate(range(0, len(words), step)):
        segment = " ".join(words[start : start + chunk_size])
        chunks.append(
            DocumentChunk(
                chunk_id=f"{source_id}#chunk-{idx}",
                source_id=source_id,
                title=title,
                text=segment,
                language=language,
                rights_status=rights_status,
            )
        )
        if start + chunk_size >= len(words):
            break
    return chunks


class FinanceKnowledgeRetriever:
    """Deterministic TF-IDF cosine retriever with similarity thresholding."""

    def __init__(self, chunks: Sequence[DocumentChunk] = ()) -> None:
        self._chunks: List[DocumentChunk] = list(chunks)
        self._idf: Dict[str, float] = {}
        self._doc_vecs: List[Dict[str, float]] = []
        self._build_index()

    def _build_index(self) -> None:
        n_docs = len(self._chunks)
        if n_docs == 0:
            self._idf = {}
            self._doc_vecs = []
            return
        df: Counter[str] = Counter()
        tokenized = []
        for ch in self._chunks:
            toks = _tokenize(ch.text + " " + ch.title)
            tokenized.append(toks)
            df.update(set(toks))

        self._idf = {
            term: math.log((1.0 + n_docs) / (1.0 + freq)) + 1.0
            for term, freq in df.items()
        }
        self._doc_vecs = [self._tfidf_vec(toks) for toks in tokenized]

    def _tfidf_vec(self, tokens: Sequence[str]) -> Dict[str, float]:
        counts = Counter(tokens)
        total = max(1, len(tokens))
        vec = {
            t: (c / total) * self._idf.get(t, 1.0)
            for t, c in counts.items()
            if t in self._idf
        }
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm > 0:
            vec = {k: v / norm for k, v in vec.items()}
        return vec

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        min_score: float = 0.05,
    ) -> List[RetrievalResult]:
        """Return top_k chunks above min_score, or [] if none match."""
        if not self._chunks or not query.strip():
            return []
        q_vec = self._tfidf_vec(_tokenize(query))
        if not q_vec:
            return []

        scored: List[RetrievalResult] = []
        for ch, d_vec in zip(self._chunks, self._doc_vecs):
            score = sum(q_vec[t] * d_vec.get(t, 0.0) for t in q_vec)
            if score >= min_score:
                scored.append(RetrievalResult(chunk=ch, score=round(score, 6)))
        scored.sort(key=lambda r: r.score, reverse=True)
        return scored[:top_k]


def render_citations(results: Sequence[RetrievalResult]) -> str:
    """Render deterministic provenance citations or an explicit empty-retrieval note."""
    if not results:
        return "No verified knowledge passages retrieved."
    lines = ["Sources:"]
    for idx, res in enumerate(results, start=1):
        lines.append(
            f"[{idx}] {res.chunk.title} ({res.chunk.source_id}, "
            f"chunk={res.chunk.chunk_id}, score={res.score:.3f})"
        )
    return "\n".join(lines)

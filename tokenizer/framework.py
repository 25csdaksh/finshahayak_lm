"""
Tokenizer experimentation, approved-corpus gating, and multilingual evaluation framework.

Note: This module does NOT train a production tokenizer on unapproved or empty corpora.
"""

import json
import unicodedata
from pathlib import Path
from typing import Any, Dict, List

from data.schema import DatasetRecord
from scripts.artifact_hash import compute_sha256, verify_sha256_manifest, write_sha256_manifest


class TokenizerTrainingBlockedError(RuntimeError):
    """Raised when tokenizer training is attempted on an empty or unapproved corpus."""


def check_corpus_gate(records: List[DatasetRecord]) -> None:
    """Enforce that tokenizer training only runs on non-empty, approved corpus records."""
    if not records:
        raise TokenizerTrainingBlockedError(
            "BLOCKED: Approved corpus is empty (0 records). Cannot train tokenizer."
        )
    for r in records:
        if r.quality_status != "approved" or r.license_status != "approved":
            raise TokenizerTrainingBlockedError(
                f"BLOCKED: Record '{r.record_id}' is not approved for training."
            )


class ReferenceByteTokenizer:
    """
    Deterministic, lossless UTF-8 byte-level reference tokenizer for unit-testing
    round-trip preservation, serialization, and evaluation metrics without
    requiring external pretrained assets.
    """

    def __init__(self, seed: int = 42) -> None:
        self.seed = seed
        self.vocab_size = 256

    def encode(self, text: str) -> List[int]:
        if not text:
            return []
        normalized = unicodedata.normalize("NFC", text)
        return list(normalized.encode("utf-8"))

    def decode(self, token_ids: List[int]) -> str:
        if not token_ids:
            return ""
        return bytes(token_ids).decode("utf-8", errors="strict")

    def save(self, out_dir: Path) -> Path:
        out_dir.mkdir(parents=True, exist_ok=True)
        artifact = out_dir / "reference_tokenizer.json"
        payload = {
            "type": "ReferenceByteTokenizer",
            "vocab_size": self.vocab_size,
            "seed": self.seed,
        }
        artifact.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        write_sha256_manifest(artifact)
        return artifact

    @classmethod
    def load(cls, artifact_path: Path) -> "ReferenceByteTokenizer":
        ver = verify_sha256_manifest(artifact_path)
        if not ver["valid"]:
            raise ValueError(f"Tokenizer manifest verification failed: {ver['error']}")
        data = json.loads(artifact_path.read_text(encoding="utf-8"))
        return cls(seed=int(data["seed"]))


def evaluate_tokenizer_on_fixtures(
    tok: ReferenceByteTokenizer,
    fixtures: Dict[str, List[str]],
) -> Dict[str, Any]:
    """
    Evaluate encode/decode round-trip accuracy, token fertility, and char-to-token
    ratio on clearly marked synthetic/unit-test fixtures.
    """
    results: Dict[str, Any] = {}
    for lang, texts in fixtures.items():
        total_chars = 0
        total_words = 0
        total_tokens = 0
        round_trip_ok = 0
        for t in texts:
            ids = tok.encode(t)
            dec = tok.decode(ids)
            if dec == unicodedata.normalize("NFC", t):
                round_trip_ok += 1
            total_chars += len(t)
            total_words += max(1, len(t.split())) if t.strip() else 0
            total_tokens += len(ids)

        results[lang] = {
            "sample_count": len(texts),
            "round_trip_accuracy": round_trip_ok / len(texts) if texts else 1.0,
            "total_chars": total_chars,
            "total_tokens": total_tokens,
            "tokens_per_word_fertility": round(total_tokens / total_words, 3) if total_words else 0.0,
            "chars_per_token": round(total_chars / total_tokens, 3) if total_tokens else 0.0,
        }
    return results


def estimate_embedding_and_softmax_params(
    vocab_size: int,
    d_model: int,
    tied_embeddings: bool = False,
) -> Dict[str, int]:
    """Transparently compute embedding and LM-head parameter counts."""
    emb_params = vocab_size * d_model
    head_params = 0 if tied_embeddings else vocab_size * d_model
    return {
        "vocab_size": vocab_size,
        "d_model": d_model,
        "tied_embeddings": tied_embeddings,
        "embedding_params": emb_params,
        "lm_head_params": head_params,
        "total_vocab_params": emb_params + head_params,
    }

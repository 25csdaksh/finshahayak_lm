"""Phase 21 tokenizer benchmark configuration, multilingual suitability audit, and readiness gate."""

from dataclasses import dataclass
from typing import Any, Dict, List

from data.quality_assessment import evaluate_tokenizer_readiness
from data.schema import DatasetRecord

SUPPORTED_ALGORITHMS = {
    "sentencepiece_unigram",
    "sentencepiece_bpe",
    "byte_level_bpe",
    "reference_byte",
}
SUPPORTED_VOCAB_SIZES = {8000, 16000, 24000, 32000}


class TokenizerBenchmarkConfigError(ValueError):
    """Raised when tokenizer benchmark configuration is invalid."""


@dataclass
class TokenizerBenchmarkConfig:
    algorithm: str = "sentencepiece_unigram"
    vocab_size: int = 16000
    normalization: str = "NFC"
    seed: int = 42

    def validate(self) -> None:
        if self.algorithm not in SUPPORTED_ALGORITHMS:
            raise TokenizerBenchmarkConfigError(f"Unsupported algorithm: '{self.algorithm}'")
        if self.vocab_size not in SUPPORTED_VOCAB_SIZES:
            raise TokenizerBenchmarkConfigError(f"Unsupported vocab_size: {self.vocab_size}")
        if self.normalization not in {"NFC", "NONE"}:
            raise TokenizerBenchmarkConfigError(f"Unsupported normalization: '{self.normalization}'")


def audit_multilingual_corpus_suitability(records: List[DatasetRecord]) -> Dict[str, Any]:
    """Audit approved corpus suitability for EN/HI/GU tokenizer training."""
    approved = [r for r in records if r.quality_status == "approved" and r.license_status == "approved"]
    if not approved:
        return {
            "status": "CORPUS_EMPTY",
            "benchmark_status": "TOKENIZER_BENCHMARK_BLOCKED",
            "total_records": 0,
            "languages": {"en": 0, "hi": 0, "gu": 0},
        }

    by_lang: Dict[str, Dict[str, int]] = {
        "en": {"records": 0, "chars": 0, "words": 0},
        "hi": {"records": 0, "chars": 0, "words": 0},
        "gu": {"records": 0, "chars": 0, "words": 0},
    }
    for r in approved:
        if r.language in by_lang:
            by_lang[r.language]["records"] += 1
            by_lang[r.language]["chars"] += len(r.normalized_text)
            by_lang[r.language]["words"] += len(r.normalized_text.split())

    return {
        "status": "CORPUS_AVAILABLE",
        "benchmark_status": "READY_FOR_BENCHMARK",
        "total_records": len(approved),
        "languages": by_lang,
    }


def run_tokenizer_benchmark_gate(
    records: List[DatasetRecord],
    cfg: TokenizerBenchmarkConfig,
) -> Dict[str, Any]:
    """Fail-closed tokenizer training readiness gate."""
    cfg.validate()
    gate = evaluate_tokenizer_readiness(records)
    if not gate["ready"]:
        return {
            "ready": False,
            "status": "TOKENIZER_TRAINING_NOT_READY",
            "reason_codes": gate["reason_codes"],
        }
    return {
        "ready": True,
        "status": "TOKENIZER_TRAINING_READY",
        "reason_codes": [],
    }

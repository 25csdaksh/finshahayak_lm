"""Phase 14 corpus quality assessment and fail-closed tokenizer readiness gate."""

from collections import Counter
from dataclasses import dataclass
from typing import Any, Dict, List

from data.schema import DatasetRecord


@dataclass
class QualityPolicy:
    version: str = "1.0.0"
    min_approved_records: int = 1
    max_duplicate_rate: float = 0.05
    require_all_languages: bool = True


def _detect_script_counts(text: str) -> Dict[str, int]:
    latin = sum(1 for c in text if "A" <= c <= "Z" or "a" <= c <= "z")
    devanagari = sum(1 for c in text if "\u0900" <= c <= "\u097f")
    gujarati = sum(1 for c in text if "\u0a80" <= c <= "\u0aff")
    return {"latin": latin, "devanagari": devanagari, "gujarati": gujarati}


def assess_corpus_quality(
    records: List[DatasetRecord],
    policy: QualityPolicy | None = None,
) -> Dict[str, Any]:
    """Compute corpus quality metrics safely, handling zero-record corpora without NaN/Inf."""
    pol = policy or QualityPolicy()
    total = len(records)
    approved = [r for r in records if r.quality_status == "approved" and r.license_status == "approved"]
    n_app = len(approved)

    if total == 0 or n_app == 0:
        return {
            "policy_version": pol.version,
            "status": "NOT_READY",
            "total_source_records": total,
            "total_approved_records": n_app,
            "rights_cleared_pct": "NOT_AVAILABLE",
            "pii_cleared_pct": "NOT_AVAILABLE",
            "duplicate_rate": "NOT_AVAILABLE",
            "language_distribution": {"en": 0, "hi": 0, "gu": 0},
            "topic_distribution": {},
            "total_chars": 0,
            "violations": ["EMPTY_APPROVED_CORPUS"],
        }

    lang_dist = dict(Counter(r.language for r in approved))
    topic_dist = dict(Counter(r.domain for r in approved))
    hashes = [r.deduplication_hash for r in approved if r.deduplication_hash]
    dup_count = len(hashes) - len(set(hashes))
    dup_rate = round(dup_count / n_app, 4)

    violations: List[str] = []
    if n_app < pol.min_approved_records:
        violations.append("BELOW_MIN_APPROVED_RECORDS")
    if dup_rate > pol.max_duplicate_rate:
        violations.append("EXCEEDS_MAX_DUPLICATE_RATE")
    if pol.require_all_languages and not all(lang_dist.get(l, 0) > 0 for l in ("en", "hi", "gu")):
        violations.append("MISSING_REQUIRED_LANGUAGES")

    return {
        "policy_version": pol.version,
        "status": "PASS" if not violations else "FAIL",
        "total_source_records": total,
        "total_approved_records": n_app,
        "rights_cleared_pct": 100.0,
        "pii_cleared_pct": 100.0,
        "duplicate_rate": dup_rate,
        "language_distribution": lang_dist,
        "topic_distribution": topic_dist,
        "total_chars": sum(len(r.normalized_text) for r in approved),
        "violations": violations,
    }


def evaluate_tokenizer_readiness(
    records: List[DatasetRecord],
    policy: QualityPolicy | None = None,
) -> Dict[str, Any]:
    """Fail-closed tokenizer training readiness gate with explicit reason codes."""
    report = assess_corpus_quality(records, policy)
    if report["total_approved_records"] == 0:
        return {
            "status": "NOT_READY",
            "ready": False,
            "reason_codes": ["EMPTY_APPROVED_CORPUS"],
        }
    if report["violations"]:
        return {
            "status": "BLOCKED",
            "ready": False,
            "reason_codes": report["violations"],
        }
    return {
        "status": "READY",
        "ready": True,
        "reason_codes": [],
    }

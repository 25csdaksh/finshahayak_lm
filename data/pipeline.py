"""Reproducible dataset curation, deduplication, and leakage-free splitting pipeline."""

import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

import yaml

from data.cleaning import clean_text
from data.schema import DatasetRecord, compute_dedup_hash, validate_record


def load_source_registry(registry_path: Path) -> Dict[str, Dict[str, Any]]:
    """Load source registry YAML and index by source_id."""
    data = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    sources = data.get("sources", []) if isinstance(data, dict) else []
    return {s["source_id"]: s for s in sources if isinstance(s, dict) and "source_id" in s}


def process_records(
    raw_records: List[DatasetRecord],
    registry: Dict[str, Dict[str, Any]],
    seed: int = 42,
    train_ratio: float = 0.8,
    val_ratio: float = 0.1,
) -> Tuple[List[DatasetRecord], Dict[str, Any]]:
    """
    Process raw records through license filtering, cleaning, deduplication,
    and document-level deterministic splitting.

    Raw records are not mutated in-place; new DatasetRecord instances are returned.
    """
    seen_hashes: set[str] = set()
    processed: List[DatasetRecord] = []
    exclusion_counts: Counter[str] = Counter()

    for raw in raw_records:
        src_meta = registry.get(raw.source_id)
        if src_meta is None or not src_meta.get("approved_for_ingestion", False):
            rec = DatasetRecord(
                record_id=raw.record_id,
                source_id=raw.source_id,
                source_document=raw.source_document,
                language=raw.language,
                domain=raw.domain,
                content_type=raw.content_type,
                raw_text=raw.raw_text,
                normalized_text="",
                quality_status="excluded",
                license_status="unverified" if src_meta is None else "restricted",
                deduplication_hash="",
                split="excluded",
                exclusion_reason="unverified_or_unapproved_source",
            )
            validate_record(rec)
            processed.append(rec)
            exclusion_counts["unverified_or_unapproved_source"] += 1
            continue

        norm_text, clean_err = clean_text(raw.raw_text)
        if clean_err is not None:
            rec = DatasetRecord(
                record_id=raw.record_id,
                source_id=raw.source_id,
                source_document=raw.source_document,
                language=raw.language,
                domain=raw.domain,
                content_type=raw.content_type,
                raw_text=raw.raw_text,
                normalized_text=norm_text,
                quality_status="excluded",
                license_status="approved",
                deduplication_hash="",
                split="excluded",
                exclusion_reason=clean_err,
            )
            validate_record(rec)
            processed.append(rec)
            exclusion_counts[clean_err] += 1
            continue

        dedup_hash = compute_dedup_hash(norm_text)
        if dedup_hash in seen_hashes:
            rec = DatasetRecord(
                record_id=raw.record_id,
                source_id=raw.source_id,
                source_document=raw.source_document,
                language=raw.language,
                domain=raw.domain,
                content_type=raw.content_type,
                raw_text=raw.raw_text,
                normalized_text=norm_text,
                quality_status="excluded",
                license_status="approved",
                deduplication_hash=dedup_hash,
                split="excluded",
                exclusion_reason="duplicate",
            )
            validate_record(rec)
            processed.append(rec)
            exclusion_counts["duplicate"] += 1
            continue

        seen_hashes.add(dedup_hash)
        rec = DatasetRecord(
            record_id=raw.record_id,
            source_id=raw.source_id,
            source_document=raw.source_document,
            language=raw.language,
            domain=raw.domain,
            content_type=raw.content_type,
            raw_text=raw.raw_text,
            normalized_text=norm_text,
            quality_status="approved",
            license_status="approved",
            deduplication_hash=dedup_hash,
            split="train",  # assigned below by document group
            exclusion_reason=None,
        )
        validate_record(rec)
        processed.append(rec)

    # Document-level grouped deterministic splitting to prevent leakage
    approved = [r for r in processed if r.quality_status == "approved"]
    doc_groups: Dict[str, List[DatasetRecord]] = defaultdict(list)
    for r in approved:
        doc_groups[r.source_document].append(r)

    doc_keys = sorted(doc_groups.keys())
    rng = random.Random(seed)
    rng.shuffle(doc_keys)

    n_docs = len(doc_keys)
    n_train = max(1, int(n_docs * train_ratio)) if n_docs >= 3 else n_docs
    n_val = max(1, int(n_docs * val_ratio)) if n_docs >= 3 else 0

    for idx, doc_id in enumerate(doc_keys):
        if idx < n_train:
            assigned_split = "train"
        elif idx < n_train + n_val:
            assigned_split = "val"
        else:
            assigned_split = "test"
        for r in doc_groups[doc_id]:
            r.split = assigned_split

    audit = build_audit_summary(processed, exclusion_counts)
    return processed, audit


def build_audit_summary(
    records: List[DatasetRecord],
    exclusion_counts: Counter[str],
) -> Dict[str, Any]:
    """Build dataset, language, and split audit summaries."""
    approved = [r for r in records if r.quality_status == "approved"]
    lang_counts = Counter(r.language for r in approved)
    domain_counts = Counter(r.domain for r in approved)
    split_counts = Counter(r.split for r in approved)

    split_docs: Dict[str, set[str]] = defaultdict(set)
    for r in approved:
        split_docs[r.split].add(r.source_document)

    # Verify zero document overlap across splits
    train_docs = split_docs["train"]
    val_docs = split_docs["val"]
    test_docs = split_docs["test"]
    doc_overlap = len((train_docs & val_docs) | (train_docs & test_docs) | (val_docs & test_docs))

    total_chars = sum(len(r.normalized_text) for r in approved)

    return {
        "total_input_records": len(records),
        "approved_records": len(approved),
        "excluded_records": len(records) - len(approved),
        "exclusion_reasons": dict(exclusion_counts),
        "language_distribution": dict(lang_counts),
        "domain_distribution": dict(domain_counts),
        "split_distribution": dict(split_counts),
        "document_counts_per_split": {k: len(v) for k, v in split_docs.items()},
        "cross_split_document_overlap": doc_overlap,
        "total_normalized_chars": total_chars,
        "approx_whitespace_tokens": sum(len(r.normalized_text.split()) for r in approved),
    }

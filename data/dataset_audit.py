"""Phase 18 auditable dataset inspection and readiness summary."""

from collections import Counter
from typing import Any, Dict, List

from data.corpus_ops import screen_pii
from data.corpus_status import build_corpus_status_report
from data.review_workflow import ReviewedSubmission


def run_dataset_audit(submissions: List[ReviewedSubmission]) -> Dict[str, Any]:
    """
    Produce an auditable dataset inspection report from ReviewedSubmission objects.
    Distinguishes imported records from approved/export-eligible records.
    """
    base = build_corpus_status_report(total_assignments=0, submissions=submissions)
    record_ids = [s.record_id for s in submissions]
    hashes = [s.content_hash for s in submissions]
    dup_ids = len(record_ids) - len(set(record_ids))
    dup_hashes = len(hashes) - len(set(hashes))
    pii_flagged = sum(1 for s in submissions if screen_pii(s.body_text)["pii_detected"])

    export_eligible = base["export_eligible_records"]
    empty_or_unready = export_eligible == 0

    return {
        "phase": 18,
        "total_imported_records": len(submissions),
        "approved_records": base["approved_records"],
        "rejected_records": base["rejected_records"],
        "revoked_records": base["revoked_records"],
        "export_eligible_records": export_eligible,
        "duplicate_record_ids": dup_ids,
        "duplicate_hashes": dup_hashes,
        "pii_flagged_records": pii_flagged,
        "language_coverage": base["counts_by_language"] if submissions else {"en": 0, "hi": 0, "gu": 0},
        "topic_coverage": base["counts_by_category"],
        "readiness": {
            "corpus": "CORPUS_NOT_READY" if empty_or_unready else "CORPUS_READY",
            "dataset_export": "DATASET_EXPORT_NOT_READY" if empty_or_unready else "DATASET_EXPORT_READY",
            "tokenizer": "TOKENIZER_NOT_READY" if empty_or_unready else "TOKENIZER_READY",
            "pretraining": "PRETRAINING_NOT_READY",
        },
    }

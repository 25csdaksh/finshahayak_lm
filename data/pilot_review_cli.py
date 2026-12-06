"""Phase 211-220: Owner Review CLI for staging_pilot_corpus.jsonl."""
from __future__ import annotations

import argparse
import json
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from data.original_factory import OriginalContentRecord, evaluate_record_eligibility

INVALID_REVIEWER_IDS = frozenset({
    "YOUR_REAL_ID",
    "YOUR_ACTUAL_ID",
    "REAL_REVIEWER_ID",
    "PLACEHOLDER",
    "TEST",
    "DUMMY",
    "UNKNOWN",
    "NONE",
    "N/A",
})

ALLOWED_DECISIONS = (
    "NEEDS_CORRECTION",
    "NEEDS_MORE_EVIDENCE",
    "REJECTED",
    "REVIEW_COMPLETE_PENDING_QUALITY_GATE",
    "REVIEW_COMPLETE_PENDING_RIGHTS",
)


def load_pilot_records(path: Path = Path("data/staging_pilot_corpus.jsonl")) -> List[Dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _to_record(row: Dict[str, Any]) -> OriginalContentRecord:
    clean = {k: v for k, v in row.items() if k != "content_hash"}
    return OriginalContentRecord(**clean)


def submit_pilot_review(
    record_id: str,
    reviewer_id: str,
    decision: str,
    evidence_ref: str = "",
    notes: str = "",
    corpus_path: Path = Path("data/staging_pilot_corpus.jsonl"),
    audit_path: Path = Path("reports/pilot_owner_reviews.jsonl"),
) -> Dict[str, Any]:
    rid = reviewer_id.strip()
    if not rid or rid.upper() in INVALID_REVIEWER_IDS:
        raise ValueError(f"Invalid or placeholder reviewer_id: {reviewer_id!r}")
    if decision not in ALLOWED_DECISIONS:
        raise ValueError(f"Unsupported decision: {decision}")

    rows = load_pilot_records(corpus_path)
    target = next((r for r in rows if r["record_id"] == record_id), None)
    if target is None:
        raise KeyError(f"Record not found: {record_id}")

    rec = _to_record(target)
    ts = datetime.now(timezone.utc).isoformat()
    reviewed_rec = replace(
        rec,
        review_status=decision,
        reviewer_id=rid,
        reviewed_version=rec.version,
        review_timestamp=ts,
    )
    elig = evaluate_record_eligibility(reviewed_rec, provenance_evidence_ref=evidence_ref)
    entry = {
        "record_id": record_id,
        "reviewer_id": rid,
        "timestamp": ts,
        "previous_state": rec.review_status,
        "new_state": decision,
        "evidence_ref": evidence_ref.strip(),
        "notes": notes,
        "content_hash": target.get("content_hash", ""),
        "eligibility": elig,
    }
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    with audit_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def compute_review_dashboard(
    corpus_path: Path = Path("data/staging_pilot_corpus.jsonl"),
    audit_path: Path = Path("reports/pilot_owner_reviews.jsonl"),
) -> Dict[str, int]:
    """Compute review progress dynamically from persisted corpus and audit files."""
    rows = load_pilot_records(corpus_path) if corpus_path.exists() else []
    reviews: Dict[str, Dict[str, Any]] = {}
    if audit_path.exists():
        for line in audit_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                item = json.loads(line)
                reviews[item["record_id"]] = item

    eligible_count = sum(
        1 for r in reviews.values() if r.get("eligibility", {}).get("eligible") is True
    )
    return {
        "total_staging_records": len(rows),
        "reviewed": len(reviews),
        "needs_correction": sum(1 for r in reviews.values() if r.get("new_state") == "NEEDS_CORRECTION"),
        "needs_more_evidence": sum(1 for r in reviews.values() if r.get("new_state") == "NEEDS_MORE_EVIDENCE"),
        "rejected": sum(1 for r in reviews.values() if r.get("new_state") == "REJECTED"),
        "rights_pending": sum(1 for r in reviews.values() if r.get("new_state") == "REVIEW_COMPLETE_PENDING_RIGHTS"),
        "eligible": eligible_count,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="FinSahayakLM V2 Pilot Owner Review CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("review-list")
    sub.add_parser("progress-dashboard")

    det = sub.add_parser("review-detail")
    det.add_argument("--record-id", required=True)

    rev = sub.add_parser("submit-review")
    rev.add_argument("--record-id", required=True)
    rev.add_argument("--reviewer-id", required=True)
    rev.add_argument("--decision", required=True, choices=ALLOWED_DECISIONS)
    rev.add_argument("--evidence-ref", default="")
    rev.add_argument("--notes", default="")

    args = parser.parse_args()
    if args.cmd == "review-list":
        for row in load_pilot_records():
            elig = evaluate_record_eligibility(_to_record(row))
            print(f"{row['record_id']} | {row['language']} | {row['review_status']} | blockers={elig['blocking_reasons']}")
    elif args.cmd == "progress-dashboard":
        print(json.dumps(compute_review_dashboard(), indent=2))
    elif args.cmd == "review-detail":
        row = next((r for r in load_pilot_records() if r["record_id"] == args.record_id), None)
        if row is None:
            raise SystemExit(f"Record not found: {args.record_id}")
        elig = evaluate_record_eligibility(_to_record(row))
        print(json.dumps({"record": row, "eligibility": elig}, ensure_ascii=False, indent=2))
    elif args.cmd == "submit-review":
        entry = submit_pilot_review(
            record_id=args.record_id,
            reviewer_id=args.reviewer_id,
            decision=args.decision,
            evidence_ref=args.evidence_ref,
            notes=args.notes,
        )
        print(json.dumps(entry, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

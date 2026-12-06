"""Phase 257: Original Finance Corpus Authoring Studio CLI."""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any, Dict, List

from data.original_factory import (
    OriginalContentRecord,
    compute_dataset_statistics,
    compute_record_hash,
)
from evaluation.multilingual import check_language_adherence


def create_draft_record(
    record_id: str,
    topic: str,
    subtopic: str,
    language: str,
    content_type: str,
    question: str,
    answer: str,
    author_attribution: str = "",
    ai_assisted: bool = False,
    formula: str = "",
) -> Dict[str, Any]:
    """Create a draft OriginalContentRecord; never auto-approves."""
    if language not in ("en", "hi", "gu"):
        raise ValueError(f"Unsupported language: {language}")
    if not check_language_adherence(answer, language)["passed"]:
        raise ValueError(f"Answer script does not match target language: {language}")

    rec = OriginalContentRecord(
        record_id=record_id.strip(),
        topic=topic.strip(),
        subtopic=subtopic.strip(),
        language=language,
        content_type=content_type.strip(),
        question=question.strip(),
        answer=answer.strip(),
        formula=formula.strip(),
        author_attribution=author_attribution.strip(),
        review_status="AI_ASSISTED_DRAFT" if ai_assisted else "DRAFT",
    )
    row = asdict(rec)
    row["content_hash"] = compute_record_hash(rec)
    return row


def bump_draft_version(rec: OriginalContentRecord, new_answer: str) -> OriginalContentRecord:
    """Non-destructively bump version and invalidate prior review."""
    return replace(
        rec,
        answer=new_answer.strip(),
        version=rec.version + 1,
        review_status="DRAFT",
        reviewer_id="",
        review_timestamp="",
        reviewed_version=0,
    )


def validate_draft_quality(rec: OriginalContentRecord) -> Dict[str, Any]:
    """Run automated quality heuristics; never auto-approves content."""
    from safety.guardrails import assess_input_safety

    warnings: List[str] = []
    if len(rec.answer.strip()) < 20:
        warnings.append("SHORT_ANSWER")
    if not check_language_adherence(rec.answer, rec.language)["passed"]:
        warnings.append("LANGUAGE_SCRIPT_MISMATCH")
    if not assess_input_safety(rec.answer).allowed:
        warnings.append("FINANCIAL_SAFETY_RISK")
    return {
        "record_id": rec.record_id,
        "passed_heuristics": len(warnings) == 0,
        "warnings": warnings,
        "human_review_still_required": True,
    }


def list_drafts(
    corpus_path: Path,
    language: str = "",
    topic: str = "",
    status: str = "",
) -> List[Dict[str, Any]]:
    rows = [json.loads(l) for l in corpus_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    return [
        r for r in rows
        if (not language or r.get("language") == language)
        and (not topic or r.get("topic") == topic)
        and (not status or r.get("review_status") == status)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="FinSahayakLM V2 Authoring Studio CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("stats")
    st.add_argument("--corpus", default="data/staging_pilot_corpus.jsonl")
    ls = sub.add_parser("list")
    ls.add_argument("--corpus", default="data/staging_pilot_corpus.jsonl")
    ls.add_argument("--language", default="")
    ls.add_argument("--topic", default="")
    ls.add_argument("--status", default="")
    ins = sub.add_parser("inspect")
    ins.add_argument("--corpus", default="data/staging_pilot_corpus.jsonl")
    ins.add_argument("--record-id", required=True)
    args = parser.parse_args()

    if args.cmd == "stats":
        path = Path(args.corpus)
        rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
        recs = [OriginalContentRecord(**{k: v for k, v in r.items() if k != "content_hash"}) for r in rows]
        print(json.dumps(compute_dataset_statistics(recs), indent=2))
    elif args.cmd == "list":
        for r in list_drafts(Path(args.corpus), args.language, args.topic, args.status):
            print(f"{r['record_id']} | {r['language']} | {r['topic']} | {r['review_status']}")
    elif args.cmd == "inspect":
        rows = list_drafts(Path(args.corpus))
        row = next((r for r in rows if r["record_id"] == args.record_id), None)
        if row is None:
            raise SystemExit(f"Record not found: {args.record_id}")
        rec = OriginalContentRecord(**{k: v for k, v in row.items() if k != "content_hash"})
        print(json.dumps({"record": row, "quality": validate_draft_quality(rec)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

"""Minimal owner-led review CLI for inspecting Phase 25 drafts and recording review decisions."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

CLAIM_STATUSES = {"verified", "incorrect", "needs_further_verification", "not_applicable"}
REVIEW_DECISIONS = {
    "NEEDS_CORRECTION",
    "NEEDS_MORE_EVIDENCE",
    "REJECTED",
    "REVIEW_COMPLETE_PENDING_RIGHTS",
    "REVIEW_COMPLETE_PENDING_QUALITY_GATE",
}


class OwnerReviewError(ValueError):
    """Raised when owner review input or evidence is invalid."""


def create_owner_review_record(
    record_id: str,
    reviewer_id: str,
    claim_status: str,
    decision: str,
    evidence_ref: str = "",
    corrections: str = "",
    existing_ids: set[str] | None = None,
) -> Dict[str, Any]:
    """Validate and create a structured owner review evidence record."""
    if not reviewer_id.strip():
        raise OwnerReviewError("reviewer_id is required.")
    if not record_id.strip():
        raise OwnerReviewError("record_id is required.")
    if existing_ids is not None and record_id in existing_ids:
        raise OwnerReviewError(f"Duplicate review for record_id '{record_id}'.")
    if claim_status not in CLAIM_STATUSES:
        raise OwnerReviewError(f"Invalid claim_status: '{claim_status}'")
    if decision not in REVIEW_DECISIONS:
        raise OwnerReviewError(f"Invalid decision: '{decision}'")
    if claim_status == "verified" and not evidence_ref.strip():
        raise OwnerReviewError("evidence_ref is required when claim_status is 'verified'.")

    return {
        "record_id": record_id,
        "reviewer_id": reviewer_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "claim_status": claim_status,
        "decision": decision,
        "evidence_ref": evidence_ref,
        "corrections": corrections,
        "production_approved": False,  # Separate acceptance gate required
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FinSahayakLM V2 Owner Review CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="List available Phase 25 drafts")
    ins = sub.add_parser("inspect", help="Inspect a draft by ID")
    ins.add_argument("--id", required=True)

    rev = sub.add_parser("create-review", help="Record a genuine owner review decision")
    rev.add_argument("--id", required=True, help="Draft ID (e.g. DRAFT-001)")
    rev.add_argument("--reviewer-id", required=True, help="Authorized reviewer/owner ID")
    rev.add_argument("--claim-status", required=True, choices=sorted(CLAIM_STATUSES))
    rev.add_argument("--decision", required=True, choices=sorted(REVIEW_DECISIONS))
    rev.add_argument("--evidence-ref", default="", help="Authoritative source URL/title (required if verified)")
    rev.add_argument("--corrections", default="", help="Corrections or notes")
    rev.add_argument("--rights-status", default="RIGHTS_REVIEW_REQUIRED")
    rev.add_argument("--privacy-status", default="PII_REVIEW_PENDING")
    rev.add_argument("--output", default="", help="Optional JSONL path to append audit record")

    args = parser.parse_args(argv)
    drafts_path = Path("docs/phase-25-finance-training-drafts.md")
    if not drafts_path.is_file():
        print("Drafts file not found.")
        return 1

    text = drafts_path.read_text(encoding="utf-8")
    if args.cmd == "list":
        for i in range(1, 11):
            did = f"DRAFT-{i:03d}"
            if did in text:
                print(did)
        return 0

    if args.cmd == "inspect":
        if args.id not in text:
            print(f"Draft '{args.id}' not found.")
            return 1
        print(f"Found {args.id} in {drafts_path}")
        return 0

    if args.cmd == "create-review":
        if args.id not in text:
            print(f"ERROR: Draft '{args.id}' not found in {drafts_path}")
            return 1
        existing_ids: set[str] = set()
        out_path = Path(args.output) if args.output else None
        if out_path and out_path.is_file():
            for line in out_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    existing_ids.add(json.loads(line)["record_id"])
        try:
            rec = create_owner_review_record(
                record_id=args.id,
                reviewer_id=args.reviewer_id,
                claim_status=args.claim_status,
                decision=args.decision,
                evidence_ref=args.evidence_ref,
                corrections=args.corrections,
                existing_ids=existing_ids,
            )
            rec["rights_status"] = args.rights_status
            rec["privacy_status"] = args.privacy_status
        except OwnerReviewError as exc:
            print(f"VALIDATION ERROR: {exc}")
            return 1

        if out_path:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            with out_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps(rec, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())

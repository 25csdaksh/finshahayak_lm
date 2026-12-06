"""Phase 53: Data Quality Intelligence & Semi-Automated Authoring."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Sequence

VALID_RECORD_TYPES = (
    "Concept",
    "Explanation",
    "Question",
    "Answer",
    "Calculation",
    "Scenario",
    "Translation",
    "Misconception",
    "Safety",
)


@dataclass(frozen=True)
class AuthoringRecord:
    record_id: str
    record_type: str
    topic: str
    language: str
    content: str
    source_evidence: str = ""
    ai_assisted: bool = True
    human_approved: bool = False
    rights_status: str = "PENDING_OWNER_REVIEW"
    reviewer_id: str = ""
    rejection_reason: str = ""
    version: int = 1


def score_record_quality(rec: AuthoringRecord) -> Dict[str, object]:
    """Score record quality and flag unsupported claims or missing provenance."""
    flags: List[str] = []
    score = 1.0

    if rec.record_type not in VALID_RECORD_TYPES:
        flags.append(f"INVALID_RECORD_TYPE:{rec.record_type}")
        score -= 0.3
    if len(rec.content.strip()) < 20:
        flags.append("TOO_SHORT")
        score -= 0.3
    if not rec.source_evidence.strip():
        flags.append("MISSING_SOURCE_EVIDENCE")
        score -= 0.25
    if rec.ai_assisted and not rec.human_approved:
        flags.append("UNVERIFIED_AI_DRAFT")
    if rec.rights_status != "APPROVED":
        flags.append("RIGHTS_NOT_CLEARED")

    return {
        "record_id": rec.record_id,
        "quality_score": round(max(0.0, score), 3),
        "flags": flags,
        "priority": "HIGH" if "MISSING_SOURCE_EVIDENCE" in flags else "NORMAL",
        "export_eligible": rec.human_approved and rec.rights_status == "APPROVED" and not rec.rejection_reason,
    }


def detect_duplicate_contents(records: Sequence[AuthoringRecord]) -> List[str]:
    """Return record_ids that have duplicate normalized content hashes."""
    seen: Dict[str, str] = {}
    dups: List[str] = []
    for rec in records:
        norm = " ".join(rec.content.lower().split())
        digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()
        if digest in seen:
            dups.append(rec.record_id)
        else:
            seen[digest] = rec.record_id
    return dups

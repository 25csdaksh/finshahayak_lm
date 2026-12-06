"""Phase 6 rights-cleared corpus acquisition, revocation, PII screening, and export operations."""

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Set

from data.cleaning import contains_pii
from data.original_content import OriginalContentSubmission, integrate_approved_submissions
from scripts.artifact_hash import write_sha256_manifest

SOURCE_APPROVAL_STATES = {
    "UNVERIFIED",
    "LEGAL_REVIEW_REQUIRED",
    "PERMISSION_PENDING",
    "APPROVED_FOR_CORPUS",
    "REJECTED",
    "REVOKED",
}

_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?[6-9]\d{9}\b")


class SourceGovernanceError(ValueError):
    """Raised when source provenance or rights-clearance validation fails."""


def validate_source_entry(entry: Dict[str, Any]) -> None:
    """Validate source registry entry and enforce strict approval evidence."""
    status = entry.get("permitted_usage_status", "UNVERIFIED")
    if status not in SOURCE_APPROVAL_STATES:
        raise SourceGovernanceError(f"Invalid source status: '{status}'")
    if status == "APPROVED_FOR_CORPUS":
        if entry.get("ml_training_permitted") is not True:
            raise SourceGovernanceError("APPROVED_FOR_CORPUS requires ml_training_permitted=True.")
        for req in ("rights_holder", "permission_evidence", "reviewer", "verification_date"):
            if not entry.get(req):
                raise SourceGovernanceError(f"APPROVED_FOR_CORPUS source missing '{req}'.")


def revoke_source(registry: Dict[str, Dict[str, Any]], source_id: str, reason: str) -> None:
    """Revoke a source in the registry with an auditable reason."""
    if source_id not in registry:
        raise SourceGovernanceError(f"Unknown source_id: '{source_id}'")
    registry[source_id]["permitted_usage_status"] = "REVOKED"
    registry[source_id]["approved_for_ingestion"] = False
    registry[source_id]["revocation_reason"] = reason


def screen_pii(text: str) -> Dict[str, Any]:
    """
    Regex-based PII screening (PAN, Aadhaar-like 12-digit, email, Indian mobile).
    Limitation: Regex-based screening is not exhaustive and requires human review.
    """
    base_pii = contains_pii(text)
    phone_pii = bool(_PHONE_RE.search(text))
    return {
        "pii_detected": base_pii or phone_pii,
        "phone_detected": phone_pii,
        "limitation": "Regex-based PII detection is not exhaustive; human review required.",
    }


def export_approved_corpus(
    submissions: List[OriginalContentSubmission],
    revoked_source_ids: Set[str],
    out_dir: Path,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Export only APPROVED_FOR_CORPUS, non-revoked submissions with SHA-256 manifest.
    If 0 eligible records exist, blocks corpus file creation and returns empty readiness.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    eligible = [
        s for s in submissions
        if s.approval_status == "APPROVED_FOR_CORPUS" and s.content_id not in revoked_source_ids
    ]
    records, audit = integrate_approved_submissions(eligible, seed=seed)
    approved = [r for r in records if r.quality_status == "approved"]

    if not approved:
        return {
            "exported": False,
            "approved_records": 0,
            "status": "BLOCKED_ZERO_ELIGIBLE_RECORDS",
            "audit": audit,
        }

    export_path = out_dir / "corpus_export.jsonl"
    with export_path.open("w", encoding="utf-8") as f:
        for r in approved:
            f.write(json.dumps(r.to_dict(), ensure_ascii=False) + "\n")
    manifest = write_sha256_manifest(export_path)
    return {
        "exported": True,
        "approved_records": len(approved),
        "export_path": str(export_path),
        "manifest_path": str(manifest),
        "status": "EXPORTED",
        "audit": audit,
    }


def is_export_manifest_stale(export_path: Path, current_approved_ids: Set[str]) -> bool:
    """Detect whether an existing corpus_export.jsonl contains revoked/removed records."""
    if not export_path.is_file():
        return False
    exported_ids: Set[str] = set()
    for line in export_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            exported_ids.add(json.loads(line)["record_id"])
    return exported_ids != current_approved_ids

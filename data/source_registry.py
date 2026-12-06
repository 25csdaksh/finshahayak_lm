"""Phase 62-63: Dataset Governance, Source Registry & Eligibility Rules."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

VALID_STATUSES = (
    "discovered",
    "permission_pending",
    "rejected",
    "approved_for_retrieval",
    "approved_for_training",
    "human_verified",
    "quarantined",
)


@dataclass(frozen=True)
class SourceEntry:
    source_id: str
    publisher: str
    source_title: str
    source_url_or_reference: str
    acquisition_date: str
    content_type: str
    language: str
    license_or_permission: str
    permitted_use: str
    attribution_requirement: str
    privacy_risk: str = "LOW"
    verification_status: str = "discovered"
    reviewer: str = ""
    notes: str = ""


def is_retrieval_eligible(entry: SourceEntry) -> bool:
    """Only explicitly approved or human-verified sources are retrieval-eligible."""
    return entry.verification_status in (
        "approved_for_retrieval",
        "approved_for_training",
        "human_verified",
    )


def is_training_eligible(entry: SourceEntry) -> bool:
    """Conservative rule: only approved_for_training or human_verified with non-empty license."""
    if entry.verification_status not in ("approved_for_training", "human_verified"):
        return False
    if not entry.license_or_permission.strip():
        return False
    if entry.privacy_risk.upper() == "HIGH":
        return False
    return True


def summarize_registry(entries: List[SourceEntry]) -> Dict[str, int]:
    counts: Dict[str, int] = {s: 0 for s in VALID_STATUSES}
    for e in entries:
        if e.verification_status in counts:
            counts[e.verification_status] += 1
    return counts


RIGHTS_STATUSES = (
    "UNKNOWN",
    "PERMISSION_PENDING",
    "LICENSE_VERIFIED",
    "TRAINING_ALLOWED",
    "RETRIEVAL_ALLOWED",
    "RESTRICTED",
    "REJECTED",
    "EXPIRED",
)


@dataclass(frozen=True)
class RightsEvidence:
    """Structured rights & license evidence for a source."""

    source_id: str
    rights_status: str = "UNKNOWN"
    evidence_ref: str = ""
    human_verified: bool = False
    reviewer_id: str = ""
    verification_date: str = ""
    expiration_date: str = ""
    allow_training: bool = False
    allow_retrieval: bool = False
    allow_redistribution: bool = False
    allow_commercial: bool = False
    notes: str = ""


@dataclass(frozen=True)
class UseEligibilityDecision:
    """Per-use eligibility decision with explicit blocking reasons."""

    allowed: bool
    reasons: List[str]


def evaluate_per_use_eligibility(
    entry: SourceEntry,
    evidence: RightsEvidence | None = None,
    as_of_date: str = "2026-12-06",
) -> Dict[str, UseEligibilityDecision]:
    """Fail-closed per-use eligibility for training, retrieval, redistribution, commercial."""
    if evidence is None:
        reason = f"NO_RIGHTS_EVIDENCE:status={entry.verification_status}"
        blocked = UseEligibilityDecision(allowed=False, reasons=[reason])
        return {
            "model_training": blocked,
            "retrieval_rag": UseEligibilityDecision(
                allowed=is_retrieval_eligible(entry),
                reasons=[] if is_retrieval_eligible(entry) else [reason],
            ),
            "redistribution": blocked,
            "commercial_deployment": blocked,
        }

    if evidence.rights_status in ("UNKNOWN", "PERMISSION_PENDING", "RESTRICTED", "REJECTED", "EXPIRED"):
        reason = f"RIGHTS_STATUS_BLOCKED:{evidence.rights_status}"
        blocked = UseEligibilityDecision(allowed=False, reasons=[reason])
        return {
            "model_training": blocked,
            "retrieval_rag": blocked,
            "redistribution": blocked,
            "commercial_deployment": blocked,
        }

    if evidence.expiration_date and evidence.expiration_date < as_of_date:
        blocked = UseEligibilityDecision(allowed=False, reasons=[f"EXPIRED:{evidence.expiration_date}"])
        return {
            "model_training": blocked,
            "retrieval_rag": blocked,
            "redistribution": blocked,
            "commercial_deployment": blocked,
        }

    def _check(flag: bool, label: str, require_human: bool = True) -> UseEligibilityDecision:
        reasons: List[str] = []
        if not flag:
            reasons.append(f"{label}_NOT_PERMITTED")
        if require_human and not evidence.human_verified:
            reasons.append("HUMAN_VERIFICATION_REQUIRED")
        if not evidence.evidence_ref.strip():
            reasons.append("MISSING_EVIDENCE_REFERENCE")
        return UseEligibilityDecision(allowed=len(reasons) == 0, reasons=reasons)

    return {
        "model_training": _check(evidence.allow_training and evidence.rights_status == "TRAINING_ALLOWED", "TRAINING"),
        "retrieval_rag": _check(
            evidence.allow_retrieval and evidence.rights_status in ("RETRIEVAL_ALLOWED", "TRAINING_ALLOWED", "LICENSE_VERIFIED"),
            "RETRIEVAL",
            require_human=False,
        ),
        "redistribution": _check(evidence.allow_redistribution, "REDISTRIBUTION"),
        "commercial_deployment": _check(evidence.allow_commercial, "COMMERCIAL"),
    }

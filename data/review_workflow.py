"""Phase 11B structured human review workflow with immutable audit trail."""

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

REVIEW_STATES = {
    "SUBMITTED",
    "CONTENT_REVIEW_PENDING",
    "CONTENT_REJECTED",
    "COMPLIANCE_REVIEW_PENDING",
    "COMPLIANCE_REJECTED",
    "APPROVED",
    "REVOKED",
}

REVIEW_TRANSITIONS: Dict[str, set[str]] = {
    "SUBMITTED": {"CONTENT_REVIEW_PENDING", "CONTENT_REJECTED"},
    "CONTENT_REVIEW_PENDING": {"COMPLIANCE_REVIEW_PENDING", "CONTENT_REJECTED"},
    "CONTENT_REJECTED": {"SUBMITTED"},
    "COMPLIANCE_REVIEW_PENDING": {"APPROVED", "COMPLIANCE_REJECTED"},
    "COMPLIANCE_REJECTED": {"SUBMITTED"},
    "APPROVED": {"REVOKED"},
    "REVOKED": set(),
}


class ReviewWorkflowError(ValueError):
    """Raised when a review transition, self-approval, or integrity check fails."""


@dataclass
class ReviewedSubmission:
    record_id: str
    author_id: str
    language: str
    category: str
    body_text: str
    rights_cleared: bool = False
    pii_cleared: bool = False
    fact_checked: bool = False
    citations: List[str] = field(default_factory=list)
    status: str = "SUBMITTED"
    content_hash: str = ""
    rejection_reason: Optional[str] = None
    revision_history: List[Dict[str, Any]] = field(default_factory=list)
    audit_events: List[Dict[str, Any]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.content_hash:
            self.content_hash = hashlib.sha256(self.body_text.encode("utf-8")).hexdigest()

    def current_hash(self) -> str:
        return hashlib.sha256(self.body_text.encode("utf-8")).hexdigest()

    def transition(
        self,
        target_status: str,
        reviewer_id: str,
        reason: Optional[str] = None,
    ) -> None:
        if target_status not in REVIEW_STATES:
            raise ReviewWorkflowError(f"Unknown review state: '{target_status}'")
        if target_status not in REVIEW_TRANSITIONS.get(self.status, set()):
            raise ReviewWorkflowError(f"Invalid transition: {self.status} -> {target_status}")
        if not reviewer_id.strip():
            raise ReviewWorkflowError("reviewer_id is required.")
        if reviewer_id == self.author_id and target_status == "APPROVED":
            raise ReviewWorkflowError("Self-approval is prohibited.")
        if target_status in {"CONTENT_REJECTED", "COMPLIANCE_REJECTED", "REVOKED"} and not reason:
            raise ReviewWorkflowError(f"Rejection/revocation to '{target_status}' requires a reason.")
        if target_status == "APPROVED":
            if not (self.rights_cleared and self.pii_cleared and self.fact_checked and self.citations):
                raise ReviewWorkflowError("Cannot approve: rights, PII, fact-check, or citations incomplete.")
            if self.current_hash() != self.content_hash:
                raise ReviewWorkflowError("Content modified after hash recording; re-submission required.")

        self.audit_events.append(
            {
                "from": self.status,
                "to": target_status,
                "reviewer_id": reviewer_id,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "reason": reason,
            }
        )
        self.status = target_status
        self.rejection_reason = reason if target_status in {"CONTENT_REJECTED", "COMPLIANCE_REJECTED"} else None

    def resubmit(self, new_body_text: str) -> None:
        """Re-submit revised content while preserving prior review and revision history."""
        self.revision_history.append(
            {
                "previous_hash": self.content_hash,
                "previous_status": self.status,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            }
        )
        self.body_text = new_body_text
        self.content_hash = self.current_hash()
        self.transition("SUBMITTED", reviewer_id=self.author_id, reason=None)

    def is_export_eligible(self) -> bool:
        return (
            self.status == "APPROVED"
            and self.rights_cleared
            and self.pii_cleared
            and self.fact_checked
            and self.current_hash() == self.content_hash
        )

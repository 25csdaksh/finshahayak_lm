"""Phase 33 source provenance and claim-level verification schemas."""

from dataclasses import dataclass
from typing import Optional

CLAIM_OUTCOMES = {"verified", "unverified", "conflicting", "needs_more_evidence"}
RIGHTS_STATUSES = {"PENDING", "APPROVED", "REJECTED"}


class ProvenanceError(ValueError):
    """Raised when source provenance or claim-level evidence is invalid."""


@dataclass
class SourceProvenanceRecord:
    source_title: str
    publisher: str
    canonical_url: str
    last_checked_date: str
    content_type: str
    license_terms: str
    attribution_required: bool = True
    commercial_training_permitted: bool = False
    source_verified: bool = False
    rights_status: str = "PENDING"
    rights_approved_by: Optional[str] = None

    def validate(self) -> None:
        for fname in ("source_title", "publisher", "canonical_url", "last_checked_date", "license_terms"):
            if not getattr(self, fname).strip():
                raise ProvenanceError(f"Missing required source metadata: '{fname}'")
        if self.rights_status not in RIGHTS_STATUSES:
            raise ProvenanceError(f"Invalid rights_status: '{self.rights_status}'")
        if self.rights_status == "APPROVED" and not self.rights_approved_by:
            raise ProvenanceError("rights_approved_by is required when rights_status is APPROVED.")


@dataclass
class ClaimEvidenceRecord:
    claim_text: str
    evidence_ref: str
    locator: str
    outcome: str = "unverified"
    source_date: str = ""
    reviewer_notes: str = ""

    def validate(self) -> None:
        if not self.claim_text.strip():
            raise ProvenanceError("claim_text is required.")
        if self.outcome not in CLAIM_OUTCOMES:
            raise ProvenanceError(f"Invalid claim outcome: '{self.outcome}'")
        if self.outcome == "verified" and not self.evidence_ref.strip():
            raise ProvenanceError("evidence_ref is required when claim outcome is 'verified'.")

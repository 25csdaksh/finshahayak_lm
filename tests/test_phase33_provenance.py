"""Phase 33 source provenance and claim-level verification tests."""

import unittest

from data.provenance_verification import (
    ClaimEvidenceRecord,
    ProvenanceError,
    SourceProvenanceRecord,
)


class TestPhase33Provenance(unittest.TestCase):
    def test_missing_source_metadata_and_rights_gate(self) -> None:
        bad_src = SourceProvenanceRecord("", "RBI", "https://rbi.org.in", "2026-12-06", "guide", "All Rights Reserved")
        with self.assertRaises(ProvenanceError):
            bad_src.validate()

        # Source verified does NOT grant rights approval
        src = SourceProvenanceRecord(
            "RBI Financial Education", "RBI", "https://rbi.org.in", "2026-12-06",
            "guide", "All Rights Reserved", source_verified=True, rights_status="PENDING",
        )
        src.validate()
        self.assertEqual(src.rights_status, "PENDING")

        # APPROVED rights without reviewer fails
        src_bad_app = SourceProvenanceRecord(
            "RBI", "RBI", "https://rbi.org.in", "2026-12-06",
            "guide", "CC-BY", source_verified=True, rights_status="APPROVED", rights_approved_by=None,
        )
        with self.assertRaises(ProvenanceError):
            src_bad_app.validate()

    def test_claim_evidence_validation(self) -> None:
        with self.assertRaises(ProvenanceError):
            ClaimEvidenceRecord("Budget compares income vs expenses.", "", "p.1", outcome="verified").validate()

        c = ClaimEvidenceRecord("Budget compares income vs expenses.", "", "", outcome="needs_more_evidence")
        c.validate()


if __name__ == "__main__":
    unittest.main()

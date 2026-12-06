"""Phase 2.2 dataset-specific licensing gate and provenance tests."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ALLOWED_GATE_STATES = {
    "APPROVED_FOR_TRAINING",
    "APPROVED_WITH_ATTRIBUTION",
    "LEGAL_REVIEW_REQUIRED",
    "RESTRICTED",
    "REJECTED",
}


class TestPhase22LicensingGate(unittest.TestCase):
    def test_license_gate_states_valid(self) -> None:
        audit_path = ROOT / "reports" / "phase-02.2-license-audit.json"
        if not audit_path.is_file():
            self.skipTest("phase-02.2-license-audit.json not yet generated")
        data = json.loads(audit_path.read_text(encoding="utf-8"))
        for entry in data["datasets"]:
            self.assertIn(entry["gate_status"], ALLOWED_GATE_STATES)
            self.assertIn("license_id", entry)
            self.assertIn("commercial_use_permitted", entry)
            self.assertIn("rationale", entry)
            # Software licenses (MIT/Apache-2.0) on text datasets must not be blindly approved
            if entry["license_id"] in {"MIT", "Apache-2.0"}:
                self.assertNotEqual(entry["gate_status"], "APPROVED_FOR_TRAINING")


if __name__ == "__main__":
    unittest.main()

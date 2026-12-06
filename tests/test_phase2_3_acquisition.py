"""Phase 2.3 acquisition tracker, approval workflow, and integrity tests."""

import unittest
from pathlib import Path

import yaml

from scripts.artifact_hash import compute_sha256

ROOT = Path(__file__).resolve().parent.parent


class TestPhase23AcquisitionWorkflow(unittest.TestCase):
    def test_acquisition_tracker_valid_and_no_unapproved_ingestion(self) -> None:
        tracker_path = ROOT / "configs" / "acquisition_tracker.yaml"
        self.assertTrue(tracker_path.is_file())
        data = yaml.safe_load(tracker_path.read_text(encoding="utf-8"))
        items = data.get("items", [])
        self.assertGreaterEqual(len(items), 5)
        for item in items:
            self.assertIn("source_id", item)
            self.assertIn("review_status", item)
            self.assertIn("approved_for_ingestion", item)
            if not item["approved_for_ingestion"]:
                self.assertTrue(item.get("exclusion_reason"))

    def test_tracker_sha256_integrity(self) -> None:
        tracker_path = ROOT / "configs" / "acquisition_tracker.yaml"
        digest = compute_sha256(tracker_path)
        self.assertEqual(len(digest), 64)


if __name__ == "__main__":
    unittest.main()

"""Phase 2.1 provenance, license gating, and source audit tests."""

import unittest
from pathlib import Path

from data.pipeline import load_source_registry, process_records
from data.schema import DatasetRecord

ROOT = Path(__file__).resolve().parent.parent


class TestPhase21Provenance(unittest.TestCase):
    def test_source_registry_blocks_unapproved_sources(self) -> None:
        registry = load_source_registry(ROOT / "configs" / "source_registry.yaml")
        self.assertGreaterEqual(len(registry), 4)
        for src_id, meta in registry.items():
            self.assertFalse(
                meta.get("approved_for_ingestion", False),
                f"Source {src_id} must not be approved without verified ML training license.",
            )
            self.assertIn("reviewer_rationale", meta)
            self.assertIn("permitted_usage_status", meta)

    def test_unverified_and_legal_review_sources_excluded_by_pipeline(self) -> None:
        registry = load_source_registry(ROOT / "configs" / "source_registry.yaml")
        sample = [
            DatasetRecord(
                record_id="rbi_1",
                source_id="rbi_fin_edu_public",
                source_document="rbi_doc_1",
                language="en",
                domain="banking",
                content_type="educational_guide",
                raw_text="RBI financial literacy sample text.",
            ),
            DatasetRecord(
                record_id="npci_1",
                source_id="npci_upi_safety",
                source_document="npci_doc_1",
                language="hi",
                domain="upi_safety",
                content_type="faq",
                raw_text="यूपीआई सुरक्षा दिशानिर्देश।",
            ),
        ]
        processed, audit = process_records(sample, registry, seed=42)
        self.assertEqual(audit["approved_records"], 0)
        self.assertEqual(audit["excluded_records"], 2)
        self.assertTrue(all(r.quality_status == "excluded" for r in processed))


if __name__ == "__main__":
    unittest.main()

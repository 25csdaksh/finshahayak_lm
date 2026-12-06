"""Unit and integration tests for FinSahayakLM V2 Phase 2 dataset pipeline."""

import unittest

from data.cleaning import clean_text
from data.pipeline import process_records
from data.schema import DatasetRecord, RecordValidationError, validate_record

MOCK_REGISTRY = {
    "approved_src": {"source_id": "approved_src", "approved_for_ingestion": True},
    "unverified_src": {"source_id": "unverified_src", "approved_for_ingestion": False},
}


class TestDatasetSchemaAndCleaning(unittest.TestCase):
    def test_schema_validation_and_missing_metadata(self) -> None:
        bad = DatasetRecord(
            record_id="",
            source_id="approved_src",
            source_document="doc1",
            language="en",
            domain="banking",
            content_type="faq",
            raw_text="Sample financial education text.",
        )
        with self.assertRaises(RecordValidationError):
            validate_record(bad)

        bad_lang = DatasetRecord(
            record_id="r1",
            source_id="approved_src",
            source_document="doc1",
            language="fr",  # unsupported
            domain="banking",
            content_type="faq",
            raw_text="Sample text.",
        )
        with self.assertRaises(RecordValidationError):
            validate_record(bad_lang)

    def test_unicode_and_currency_preservation(self) -> None:
        gu_text = "<p>UPI દ્વારા ₹500 સુધીની ચુકવણી સુરક્ષિત રીતે કેવી રીતે કરવી.</p>"
        cleaned, err = clean_text(gu_text)
        self.assertIsNone(err)
        self.assertIn("₹500", cleaned)
        self.assertIn("સુરક્ષિત", cleaned)

        hi_text = "बचत खाते में ₹10,000 पर 3.5% ब्याज मिलता है।"
        cleaned_hi, err_hi = clean_text(hi_text)
        self.assertIsNone(err_hi)
        self.assertIn("₹10,000", cleaned_hi)
        self.assertIn("3.5%", cleaned_hi)

    def test_cleaning_exclusions(self) -> None:
        _, err_empty = clean_text("   ")
        self.assertEqual(err_empty, "empty_or_whitespace")

        _, err_pii = clean_text("My PAN number is ABCDE1234F for tax filing.")
        self.assertEqual(err_pii, "pii_detected")

        _, err_rep = clean_text("aaaaaaaaaaaaaaaaaaaa financial text")
        self.assertEqual(err_rep, "excessive_repeated_chars")


class TestDatasetPipelineIntegration(unittest.TestCase):
    def _sample_records(self) -> list[DatasetRecord]:
        return [
            DatasetRecord("r1", "approved_src", "doc_a", "en", "banking", "faq", "Savings account earns 3.5% interest per year."),
            DatasetRecord("r2", "approved_src", "doc_a", "en", "banking", "faq", "Never share your UPI PIN or OTP with anyone."),
            DatasetRecord("r3", "approved_src", "doc_b", "hi", "upi_safety", "faq", "कभी भी अपना यूपीआई पिन या ओटीपी किसी के साथ साझा न करें।"),
            DatasetRecord("r4", "approved_src", "doc_c", "gu", "loans_credit", "faq", "લોન લેતા પહેલા વ્યાજ દર અને EMI ની ગણતરી સમજો."),
            # Duplicate of r1
            DatasetRecord("r5", "approved_src", "doc_d", "en", "banking", "faq", "Savings account earns 3.5% interest per year."),
            # Unverified source
            DatasetRecord("r6", "unverified_src", "doc_e", "en", "taxation", "faq", "Income tax slabs depend on the chosen regime."),
        ]

    def test_license_filtering_and_deduplication(self) -> None:
        raw = self._sample_records()
        processed, audit = process_records(raw, MOCK_REGISTRY, seed=42)
        self.assertEqual(audit["approved_records"], 4)
        self.assertEqual(audit["excluded_records"], 2)
        self.assertEqual(audit["exclusion_reasons"]["duplicate"], 1)
        self.assertEqual(audit["exclusion_reasons"]["unverified_or_unapproved_source"], 1)

    def test_raw_data_immutability(self) -> None:
        raw = self._sample_records()
        original_texts = [r.raw_text for r in raw]
        original_splits = [r.split for r in raw]
        process_records(raw, MOCK_REGISTRY, seed=42)
        self.assertEqual([r.raw_text for r in raw], original_texts)
        self.assertEqual([r.split for r in raw], original_splits)

    def test_deterministic_splits_and_no_document_leakage(self) -> None:
        raw = self._sample_records()
        p1, audit1 = process_records(raw, MOCK_REGISTRY, seed=42)
        p2, audit2 = process_records(raw, MOCK_REGISTRY, seed=42)
        self.assertEqual([r.split for r in p1], [r.split for r in p2])
        self.assertEqual(audit1["cross_split_document_overlap"], 0)
        # r1 and r2 share doc_a, so they must be in the same split
        approved_p1 = {r.record_id: r.split for r in p1 if r.quality_status == "approved"}
        self.assertEqual(approved_p1["r1"], approved_p1["r2"])


if __name__ == "__main__":
    unittest.main()

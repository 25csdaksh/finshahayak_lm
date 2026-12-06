"""Phase 3 tokenizer framework, Unicode, and corpus-gate unit tests."""

import tempfile
import unittest
from pathlib import Path

from data.schema import DatasetRecord
from tokenizer.framework import (
    ReferenceByteTokenizer,
    TokenizerTrainingBlockedError,
    check_corpus_gate,
    estimate_embedding_and_softmax_params,
    evaluate_tokenizer_on_fixtures,
)


class TestPhase3TokenizerFramework(unittest.TestCase):
    def test_empty_corpus_blocks_training(self) -> None:
        with self.assertRaises(TokenizerTrainingBlockedError):
            check_corpus_gate([])

    def test_unapproved_corpus_blocks_training(self) -> None:
        rec = DatasetRecord(
            record_id="r1",
            source_id="src1",
            source_document="doc1",
            language="en",
            domain="banking",
            content_type="faq",
            raw_text="Sample",
            quality_status="approved",
            license_status="unverified",
        )
        with self.assertRaises(TokenizerTrainingBlockedError):
            check_corpus_gate([rec])

    def test_unicode_gujarati_hindi_mixed_roundtrip(self) -> None:
        tok = ReferenceByteTokenizer(seed=42)
        samples = [
            "",
            "   \n\t  ",
            "UPI PIN & IFSC: ₹1,250.50 @ 7.25% p.a. (RBI/SEBI)",
            "बचत खाते में ₹10,000 पर 3.5% ब्याज मिलता है।",
            "UPI દ્વારા ₹500 ની ચુકવણી સુરક્ષિત રીતે કરો.",
            "Mixed: EMI ₹5,000 દર મહિને + ब्याज 8.5%",
        ]
        for s in samples:
            ids = tok.encode(s)
            self.assertEqual(tok.decode(ids), s)

    def test_deterministic_encoding_and_serialization_hash(self) -> None:
        tok = ReferenceByteTokenizer(seed=42)
        text = "₹1,000 SIP in mutual funds"
        self.assertEqual(tok.encode(text), tok.encode(text))

        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            artifact = tok.save(out_dir)
            loaded = ReferenceByteTokenizer.load(artifact)
            self.assertEqual(loaded.encode(text), tok.encode(text))

            # Tamper with artifact -> must fail SHA-256 verification
            artifact.write_text('{"type": "tampered", "seed": 99}', encoding="utf-8")
            with self.assertRaises(ValueError):
                ReferenceByteTokenizer.load(artifact)

    def test_multilingual_fixture_evaluation_and_param_cost(self) -> None:
        tok = ReferenceByteTokenizer(seed=42)
        fixtures = {
            "en": ["RBI regulates Indian banks and UPI."],
            "hi": ["भारतीय रिज़र्व बैंक बैंकों का नियमन करता है।"],
            "gu": ["ભારતીય રિઝર્વ બેંક બેંકોનું નિયમન કરે છે."],
            "mixed": ["EMI ₹5,000 અને SIP ₹2,000."],
        }
        metrics = evaluate_tokenizer_on_fixtures(tok, fixtures)
        for lang in ("en", "hi", "gu", "mixed"):
            self.assertEqual(metrics[lang]["round_trip_accuracy"], 1.0)

        cost_untied = estimate_embedding_and_softmax_params(32000, 512, tied_embeddings=False)
        cost_tied = estimate_embedding_and_softmax_params(32000, 512, tied_embeddings=True)
        self.assertEqual(cost_untied["total_vocab_params"], 32_768_000)
        self.assertEqual(cost_tied["total_vocab_params"], 16_384_000)


if __name__ == "__main__":
    unittest.main()

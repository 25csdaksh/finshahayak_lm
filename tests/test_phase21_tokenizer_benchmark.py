"""Phase 21 tokenizer benchmark readiness and multilingual suitability tests."""

import unittest

from tokenizer.benchmark import (
    TokenizerBenchmarkConfig,
    TokenizerBenchmarkConfigError,
    audit_multilingual_corpus_suitability,
    run_tokenizer_benchmark_gate,
)
from tokenizer.framework import ReferenceByteTokenizer


class TestPhase21TokenizerBenchmark(unittest.TestCase):
    def test_invalid_benchmark_config_rejected(self) -> None:
        with self.assertRaises(TokenizerBenchmarkConfigError):
            TokenizerBenchmarkConfig(algorithm="unknown_algo").validate()
        with self.assertRaises(TokenizerBenchmarkConfigError):
            TokenizerBenchmarkConfig(vocab_size=12345).validate()

    def test_empty_corpus_blocks_benchmark_and_training(self) -> None:
        audit = audit_multilingual_corpus_suitability([])
        self.assertEqual(audit["status"], "CORPUS_EMPTY")
        self.assertEqual(audit["benchmark_status"], "TOKENIZER_BENCHMARK_BLOCKED")

        gate = run_tokenizer_benchmark_gate([], TokenizerBenchmarkConfig())
        self.assertFalse(gate["ready"])
        self.assertEqual(gate["status"], "TOKENIZER_TRAINING_NOT_READY")

    def test_test_only_multilingual_roundtrip(self) -> None:
        tok = ReferenceByteTokenizer(seed=42)
        for s in (
            "EMI ₹5,000 @ 8.5% p.a.",
            "बचत खाते में ₹10,000।",
            "UPI દ્વારા ₹500 ની ચુકવણી.",
        ):
            self.assertEqual(tok.decode(tok.encode(s)), s)


if __name__ == "__main__":
    unittest.main()

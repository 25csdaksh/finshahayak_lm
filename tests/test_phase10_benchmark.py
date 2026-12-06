"""Phase 10 GPU scaling, gradient accumulation, and data-separation tests."""

import json
import unittest
from pathlib import Path

from training.cli import main as cli_main

ROOT = Path(__file__).resolve().parent.parent


class TestPhase10Benchmark(unittest.TestCase):
    def test_benchmark_reports_valid_and_passed(self) -> None:
        for fname in (
            "phase-10-context-benchmark.json",
            "phase-10-batch-benchmark.json",
            "phase-10-gradient-accumulation.json",
        ):
            p = ROOT / "reports" / fname
            self.assertTrue(p.is_file(), f"Missing {fname}")
            data = json.loads(p.read_text(encoding="utf-8"))
            for r in data["results"]:
                self.assertEqual(r["status"], "PASSED")
                self.assertFalse(r["oom"])

    def test_production_corpus_gate_still_blocked(self) -> None:
        self.assertEqual(cli_main(["train"]), 1)


if __name__ == "__main__":
    unittest.main()

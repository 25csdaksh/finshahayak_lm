"""Hardware-level CUDA and VRAM smoke tests for FinSahayakLM V2."""

import unittest

from scripts.cuda_validation import validate_cuda_and_reproducibility
from scripts.vram_smoke_test import run_vram_smoke_test


class TestCUDAHardware(unittest.TestCase):
    def test_cuda_validation_suite(self) -> None:
        report = validate_cuda_and_reproducibility(seed=42)
        self.assertTrue(report["cuda_available"], "CUDA must be available")
        self.assertTrue(report["all_passed"], f"CUDA checks failed: {report['checks']}")

    def test_vram_smoke_test_50m(self) -> None:
        res = run_vram_smoke_test(batch_size=4, seq_len=1024)
        self.assertEqual(res["status"], "passed", f"VRAM smoke test failed: {res}")
        self.assertGreater(res["total_params"], 40_000_000)
        self.assertGreater(res["peak_allocated_vram_mib"], 0.0)


if __name__ == "__main__":
    unittest.main()

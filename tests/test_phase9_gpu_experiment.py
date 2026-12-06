"""Phase 9 GPU smoke experiment, weight update, and data-separation tests."""

import unittest

import torch

from scripts.gpu_smoke_experiment import run_gpu_smoke_experiment
from training.cli import main as cli_main


class TestPhase9GPUExperiment(unittest.TestCase):
    def test_production_train_remains_blocked(self) -> None:
        self.assertEqual(cli_main(["train"]), 1)

    def test_gpu_smoke_experiment_33m_passes(self) -> None:
        if not torch.cuda.is_available():
            self.skipTest("CUDA not available")
        res = run_gpu_smoke_experiment(batch_size=2, seq_len=256, grad_accum=2, num_batches=2)
        self.assertEqual(res["mode"], "TEST_ONLY")
        self.assertEqual(res["status"], "PASSED")
        self.assertEqual(res["total_params"], 33_497_600)
        self.assertTrue(res["weights_updated"])
        self.assertTrue(res["checkpoint_verified"])
        self.assertGreater(res["peak_allocated_mib"], 0.0)


if __name__ == "__main__":
    unittest.main()

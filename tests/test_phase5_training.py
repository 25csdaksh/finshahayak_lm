"""Phase 5 training pipeline, checkpointing, evaluation, and CLI gate tests."""

import tempfile
import unittest
from pathlib import Path

import torch

from model.config import ModelConfig
from model.transformer import FinSahayakTransformer
from training.checkpoint import CheckpointError, load_and_verify_checkpoint, save_checkpoint
from training.cli import main as cli_main
from training.config import TrainingConfig, TrainingConfigError
from training.data_loader import (
    TrainingReadinessError,
    check_training_readiness,
    compute_dataset_fingerprint,
    prepare_causal_batches,
)
from training.engine import LocalExperimentTracker, evaluate_lm, run_training_steps


class TestPhase5TrainingPipeline(unittest.TestCase):
    def _tiny_cfg(self, device: str = "cpu", precision: str = "fp32", grad_accum: int = 2) -> TrainingConfig:
        m_cfg = ModelConfig(
            vocab_size=64,
            context_length=16,
            n_layers=2,
            d_model=32,
            n_heads=4,
            d_ffn=64,
        )
        return TrainingConfig(
            model=m_cfg,
            batch_size=2,
            seq_length=8,
            grad_accum_steps=grad_accum,
            warmup_steps=1,
            max_steps=4,
            precision=precision,
            device=device,
            seed=42,
        )

    def test_training_config_validation(self) -> None:
        cfg = self._tiny_cfg()
        cfg.validate()
        bad = self._tiny_cfg()
        bad.seq_length = 999  # exceeds context_length=16
        with self.assertRaises(TrainingConfigError):
            bad.validate()

    def test_corpus_readiness_and_cli_gate(self) -> None:
        with self.assertRaises(TrainingReadinessError) as ctx:
            check_training_readiness([], None)
        self.assertIn("TRAINING_BLOCKED_NO_APPROVED_CORPUS", str(ctx.exception))
        self.assertEqual(cli_main(["validate-config"]), 0)
        self.assertEqual(cli_main(["check-readiness"]), 1)
        self.assertEqual(cli_main(["train"]), 1)

    def test_token_shift_and_padding_loss_masking(self) -> None:
        seqs = [[10, 11, 12, 13, 14]]
        batches = prepare_causal_batches(seqs, batch_size=1, seq_length=6, pad_token_id=0, seed=None)
        inp, lbl, mask = batches[0]
        self.assertEqual(inp[0, :4].tolist(), [10, 11, 12, 13])
        self.assertEqual(lbl[0, :4].tolist(), [11, 12, 13, 14])
        self.assertEqual(lbl[0, 4:].tolist(), [-100, -100])
        self.assertEqual(mask[0].tolist(), [1, 1, 1, 1, 0, 0])

    def test_grad_accumulation_fp32_and_tracking(self) -> None:
        cfg = self._tiny_cfg(device="cpu", precision="fp32", grad_accum=2)
        model = FinSahayakTransformer(cfg.model)
        seqs = [[1, 2, 3, 4, 5, 6, 7, 8, 9] for _ in range(8)]
        batches = prepare_causal_batches(seqs, batch_size=2, seq_length=8, seed=42)
        with tempfile.TemporaryDirectory() as tmpdir:
            tracker = LocalExperimentTracker(Path(tmpdir), "exp_test")
            res = run_training_steps(model, batches, cfg, tracker=tracker)
            self.assertEqual(res["global_step"], 2)  # 4 batches / grad_accum 2
            self.assertTrue((Path(tmpdir) / "metrics.jsonl").is_file())
            ev = evaluate_lm(model, batches, torch.device("cpu"))
            self.assertFalse(ev["nan_inf_detected"])
            self.assertGreater(ev["perplexity"], 0.0)

    def test_checkpoint_save_verify_and_corruption_detection(self) -> None:
        cfg = self._tiny_cfg(device="cpu", precision="fp32")
        model = FinSahayakTransformer(cfg.model)
        opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
        fp = compute_dataset_fingerprint([[1, 2, 3]])
        with tempfile.TemporaryDirectory() as tmpdir:
            ckpt = Path(tmpdir) / "step_1.pt"
            save_checkpoint(ckpt, model, opt, None, 1, 0, cfg, fp, "tok_fp", "exp_1")
            loaded = load_and_verify_checkpoint(ckpt, cfg, fp, "tok_fp")
            self.assertEqual(loaded["global_step"], 1)

            # Dataset mismatch must fail
            with self.assertRaises(CheckpointError):
                load_and_verify_checkpoint(ckpt, cfg, "wrong_fp", "tok_fp")

            # Corrupted checkpoint must fail SHA-256 verification
            ckpt.write_bytes(b"corrupted")
            with self.assertRaises(CheckpointError):
                load_and_verify_checkpoint(ckpt, cfg, fp, "tok_fp")


if __name__ == "__main__":
    unittest.main()

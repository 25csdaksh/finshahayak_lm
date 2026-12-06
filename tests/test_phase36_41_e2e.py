"""Phase 36-41 E2E integration tests (NON_PRODUCTION / TEST_ONLY fixtures)."""

import tempfile
import unittest
from pathlib import Path

import torch

from evaluation.benchmark import check_financial_safety, evaluate_checkpoint_on_batches
from inference.cli import main as inf_cli_main
from inference.engine import InferenceError, generate_tokens, load_verified_model_for_inference
from model.config import ModelConfig
from model.transformer import FinSahayakTransformer
from tokenizer.framework import ReferenceByteTokenizer
from training.checkpoint import save_checkpoint
from training.config import TrainingConfig
from training.data_loader import compute_dataset_fingerprint, prepare_causal_batches
from training.engine import run_training_steps


class TestPhase36To41E2E(unittest.TestCase):
    def test_financial_safety_and_cli_info(self) -> None:
        self.assertFalse(check_financial_safety("This gives guaranteed return!")["safe"])
        self.assertTrue(check_financial_safety("Never share your UPI PIN.")["safe"])
        self.assertEqual(inf_cli_main(["info"]), 0)
        self.assertEqual(inf_cli_main(["status"]), 0)

    def test_missing_checkpoint_rejected_by_inference(self) -> None:
        cfg = ModelConfig(vocab_size=256, context_length=32, n_layers=2, d_model=32, n_heads=4, d_ffn=64)
        with self.assertRaises(InferenceError):
            load_verified_model_for_inference(Path("nonexistent_ckpt.pt"), cfg)

    def test_non_production_e2e_train_eval_ckpt_infer(self) -> None:
        tok = ReferenceByteTokenizer(seed=42)
        m_cfg = ModelConfig(vocab_size=256, context_length=64, n_layers=2, d_model=32, n_heads=4, d_ffn=64)
        t_cfg = TrainingConfig(
            model=m_cfg,
            batch_size=2,
            seq_length=16,
            grad_accum_steps=1,
            warmup_steps=1,
            max_steps=4,
            precision="fp32",
            device="cpu",
            seed=42,
        )
        seqs = [tok.encode("TEST_ONLY: UPI PIN safety and budgeting basics.") for _ in range(4)]
        batches = prepare_causal_batches(seqs, batch_size=2, seq_length=16, seed=42)
        ds_fp = compute_dataset_fingerprint(seqs)

        model = FinSahayakTransformer(m_cfg)
        train_res = run_training_steps(model, batches, t_cfg)
        self.assertGreater(train_res["global_step"], 0)

        eval_res = evaluate_checkpoint_on_batches(model, batches, torch.device("cpu"))
        self.assertFalse(eval_res["nan_inf_detected"])

        with tempfile.TemporaryDirectory() as tmpdir:
            ckpt_path = Path(tmpdir) / "test_only_e2e.pt"
            opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
            save_checkpoint(ckpt_path, model, opt, None, train_res["global_step"], 0, t_cfg, ds_fp, "REF_BYTE", "TEST_ONLY")

            loaded = load_verified_model_for_inference(ckpt_path, m_cfg, device="cpu")
            prompt_ids = tok.encode("UPI")
            out_ids = generate_tokens(loaded, prompt_ids, max_new_tokens=5, temperature=0.0, device="cpu")
            self.assertEqual(len(out_ids), len(prompt_ids) + 5)


if __name__ == "__main__":
    unittest.main()

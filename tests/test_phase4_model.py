"""Phase 4 model architecture, parameter count, causal masking, and CUDA prototype tests."""

import unittest

import torch

from model.config import ModelConfig, ModelConfigError, calculate_exact_params
from model.transformer import FinSahayakTransformer
from tokenizer.framework import TokenizerTrainingBlockedError, check_corpus_gate


class TestPhase4ModelArchitecture(unittest.TestCase):
    def test_config_validation_rejects_invalid_and_pretrained(self) -> None:
        with self.assertRaises(ModelConfigError):
            ModelConfig(d_model=512, n_heads=7).validate()
        with self.assertRaises(ModelConfigError):
            ModelConfig(scratch_only=False).validate()
        with self.assertRaises(ModelConfigError):
            ModelConfig(allow_pretrained_weights=True).validate()
        with self.assertRaises(ModelConfigError):
            ModelConfig(vocab_size=0).validate()

    def test_exact_parameter_count_matches_pytorch(self) -> None:
        for tied in (True, False):
            cfg = ModelConfig(
                vocab_size=16000,
                context_length=512,
                n_layers=8,
                d_model=512,
                n_heads=8,
                d_ffn=1376,
                tied_embeddings=tied,
            )
            calc = calculate_exact_params(cfg)
            model = FinSahayakTransformer(cfg)
            actual = sum(p.numel() for p in model.parameters())
            self.assertEqual(calc["total_params"], actual)

    def test_pretrained_loading_prohibited_and_corpus_gate_active(self) -> None:
        with self.assertRaises(PermissionError):
            FinSahayakTransformer.load_pretrained("some/model")
        with self.assertRaises(TokenizerTrainingBlockedError):
            check_corpus_gate([])

    def test_causal_masking_and_cpu_forward_backward(self) -> None:
        cfg = ModelConfig(vocab_size=256, context_length=32, n_layers=2, d_model=64, n_heads=4, d_ffn=128)
        model = FinSahayakTransformer(cfg)
        model.eval()

        x1 = torch.tensor([[1, 2, 3, 4, 5]])
        x2 = torch.tensor([[1, 2, 3, 99, 100]])  # changed future tokens at pos 3,4
        with torch.no_grad():
            logits1, _ = model(x1)
            logits2, _ = model(x2)
        self.assertEqual(logits1.shape, (1, 5, 256))
        # Logits at positions 0, 1, 2 must be identical (causal)
        self.assertTrue(torch.allclose(logits1[:, :3, :], logits2[:, :3, :], atol=1e-5))

        # Training step on artificial tensor
        model.train()
        opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
        logits, loss = model(x1, labels=x1)
        self.assertIsNotNone(loss)
        self.assertTrue(torch.isfinite(loss))
        opt.zero_grad()
        loss.backward()
        opt.step()

    def test_cuda_prototype_forward_backward_vram(self) -> None:
        if not torch.cuda.is_available():
            self.skipTest("CUDA not available")
        device = torch.device("cuda:0")
        torch.cuda.init()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats(device)

        # Recommended ~33.5M Moderate-Small prototype (8 layers, d=512, vocab=16000, tied)
        cfg = ModelConfig(
            vocab_size=16000,
            context_length=1024,
            n_layers=8,
            d_model=512,
            n_heads=8,
            d_ffn=1376,
            tied_embeddings=True,
        )
        model = FinSahayakTransformer(cfg).to(device)
        opt = torch.optim.AdamW(model.parameters(), lr=3e-4)
        scaler = torch.amp.GradScaler("cuda")
        x = torch.randint(0, cfg.vocab_size, (4, 512), device=device)

        opt.zero_grad(set_to_none=True)
        with torch.amp.autocast("cuda", dtype=torch.float16):
            _, loss = model(x, labels=x)
        self.assertTrue(torch.isfinite(loss))
        scaler.scale(loss).backward()
        scaler.step(opt)
        scaler.update()
        torch.cuda.synchronize(device)

        peak_mib = torch.cuda.max_memory_allocated(device) / (1024 ** 2)
        self.assertLess(peak_mib, 5500.0)
        torch.cuda.empty_cache()


if __name__ == "__main__":
    unittest.main()

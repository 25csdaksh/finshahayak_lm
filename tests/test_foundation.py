"""Unit and real-YAML integration tests for FinSahayakLM V2."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts.artifact_hash import (
    verify_sha256_manifest,
    write_sha256_manifest,
)
from scripts.config_validator import (
    ConfigValidationError,
    load_and_validate_config,
    validate_project_config,
)
from scripts.env_audit import (
    collect_environment_report,
    get_nvidia_smi_info,
    parse_nvidia_smi_csv,
)

ROOT = Path(__file__).resolve().parent.parent

VALID_CONFIG = {
    "project": {
        "name": "FinSahayakLM V2",
        "scratch_only": True,
        "allow_pretrained_weights": False,
        "allow_external_llm_apis": False,
    },
    "hardware": {"gpu": "NVIDIA GeForce RTX 3050 Laptop GPU", "vram_gb": 6.0},
    "languages": [{"code": "en"}, {"code": "hi"}, {"code": "gu"}],
    "reproducibility": {
        "seed": 42,
        "deterministic_algorithms": True,
        "hash_algorithm": "sha256",
        "immutable_artifacts": True,
    },
    "governance": {"require_dataset_provenance": True},
}


class TestRealYAMLIntegration(unittest.TestCase):
    def test_actual_project_yaml_valid(self) -> None:
        cfg = load_and_validate_config(ROOT / "configs" / "project.yaml")
        self.assertTrue(cfg["project"]["scratch_only"])
        self.assertFalse(cfg["project"]["allow_pretrained_weights"])
        self.assertFalse(cfg["project"]["allow_external_llm_apis"])
        self.assertEqual(cfg["reproducibility"]["seed"], 42)

    def test_malformed_yaml_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_yaml = Path(tmpdir) / "bad.yaml"
            bad_yaml.write_text("project:\n  scratch_only: [unclosed\n", encoding="utf-8")
            with self.assertRaises(yaml.YAMLError):
                load_and_validate_config(bad_yaml)

    def test_forbidden_pretrained_settings_fail(self) -> None:
        bad = copy.deepcopy(VALID_CONFIG)
        bad["project"]["allow_pretrained_weights"] = True
        with self.assertRaises(ConfigValidationError):
            validate_project_config(bad)

        bad2 = copy.deepcopy(VALID_CONFIG)
        bad2["project"]["allow_external_llm_apis"] = True
        with self.assertRaises(ConfigValidationError):
            validate_project_config(bad2)

    def test_missing_multilingual_config_fails(self) -> None:
        bad = copy.deepcopy(VALID_CONFIG)
        bad["languages"] = [{"code": "en"}, {"code": "hi"}]  # missing 'gu'
        with self.assertRaises(ConfigValidationError):
            validate_project_config(bad)


class TestConfigValidationUnit(unittest.TestCase):
    def test_missing_required_key_fails(self) -> None:
        bad = copy.deepcopy(VALID_CONFIG)
        del bad["reproducibility"]
        with self.assertRaises(ConfigValidationError):
            validate_project_config(bad)

    def test_scratch_only_must_be_true(self) -> None:
        bad = copy.deepcopy(VALID_CONFIG)
        bad["project"]["scratch_only"] = False
        with self.assertRaises(ConfigValidationError):
            validate_project_config(bad)

    def test_invalid_reproducibility_types_fail(self) -> None:
        bad = copy.deepcopy(VALID_CONFIG)
        bad["reproducibility"]["seed"] = "42"
        with self.assertRaises(ConfigValidationError):
            validate_project_config(bad)

        bad_bool = copy.deepcopy(VALID_CONFIG)
        bad_bool["reproducibility"]["seed"] = True
        with self.assertRaises(ConfigValidationError):
            validate_project_config(bad_bool)


class TestArtifactIntegrityUnit(unittest.TestCase):
    def test_hash_match_and_manifest_verification(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "model.pt"
            sample.write_bytes(b"finsahayak-v2-weights")
            manifest = write_sha256_manifest(sample)
            self.assertTrue(manifest.is_file())
            res = verify_sha256_manifest(sample)
            self.assertTrue(res["valid"])
            self.assertEqual(res["status"], "ok")

    def test_hash_mismatch_fails_clearly(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "model.pt"
            sample.write_bytes(b"original")
            write_sha256_manifest(sample)
            sample.write_bytes(b"corrupted")
            res = verify_sha256_manifest(sample)
            self.assertFalse(res["valid"])
            self.assertEqual(res["status"], "hash_mismatch")

    def test_missing_artifact_and_missing_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            missing = Path(tmpdir) / "nonexistent.pt"
            res = verify_sha256_manifest(missing)
            self.assertFalse(res["valid"])
            self.assertEqual(res["status"], "missing_artifact")

            sample = Path(tmpdir) / "no_manifest.pt"
            sample.write_bytes(b"data")
            res2 = verify_sha256_manifest(sample)
            self.assertFalse(res2["valid"])
            self.assertEqual(res2["status"], "missing_manifest")

    def test_corrupted_malformed_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "model.pt"
            sample.write_bytes(b"data")
            manifest = sample.with_suffix(".pt.sha256")
            manifest.write_text("not-a-valid-sha256  model.pt\n", encoding="utf-8")
            res = verify_sha256_manifest(sample)
            self.assertFalse(res["valid"])
            self.assertEqual(res["status"], "malformed_manifest")


class TestGPUEnvironmentAuditUnit(unittest.TestCase):
    def test_multi_gpu_parsing(self) -> None:
        csv_data = (
            "NVIDIA GeForce RTX 3050 Laptop GPU, 581.86, 6144, 6000\n"
            "NVIDIA GeForce RTX 4090, 581.86, 24576, 24000\n"
        )
        gpus = parse_nvidia_smi_csv(csv_data)
        self.assertEqual(len(gpus), 2)
        self.assertEqual(gpus[0]["vram_total_mib"], 6144)
        self.assertEqual(gpus[1]["name"], "NVIDIA GeForce RTX 4090")

    def test_missing_nvidia_smi_graceful_fallback(self) -> None:
        with patch("scripts.env_audit.subprocess.run", side_effect=FileNotFoundError):
            info = get_nvidia_smi_info()
            self.assertFalse(info["available"])
            self.assertEqual(info["gpu_count"], 0)

    def test_environment_report_serializable(self) -> None:
        report = collect_environment_report()
        self.assertIsInstance(json.dumps(report), str)


if __name__ == "__main__":
    unittest.main()

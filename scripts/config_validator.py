"""Strict YAML configuration validator for FinSahayakLM V2."""

from pathlib import Path
from typing import Any, Dict, List

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None


class ConfigValidationError(ValueError):
    """Raised when project configuration fails schema or policy validation."""


def validate_project_config(config: Any) -> Dict[str, Any]:
    """Validate parsed project configuration dictionary."""
    if not isinstance(config, dict):
        raise ConfigValidationError("Root configuration must be a YAML mapping/dict.")

    required_top_keys = ["project", "hardware", "languages", "reproducibility", "governance"]
    for key in required_top_keys:
        if key not in config:
            raise ConfigValidationError(f"Missing required top-level key: '{key}'")
        if config[key] is None:
            raise ConfigValidationError(f"Top-level key '{key}' cannot be null.")

    project = config["project"]
    if not isinstance(project, dict):
        raise ConfigValidationError("'project' must be a mapping.")
    if project.get("scratch_only") is not True:
        raise ConfigValidationError("'project.scratch_only' must be boolean true.")
    if project.get("allow_pretrained_weights") is not False:
        raise ConfigValidationError("'project.allow_pretrained_weights' must be boolean false.")
    if project.get("allow_external_llm_apis") is not False:
        raise ConfigValidationError("'project.allow_external_llm_apis' must be boolean false.")

    repro = config["reproducibility"]
    if not isinstance(repro, dict):
        raise ConfigValidationError("'reproducibility' must be a mapping.")
    seed = repro.get("seed")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ConfigValidationError("'reproducibility.seed' must be an integer.")
    if repro.get("deterministic_algorithms") is not True:
        raise ConfigValidationError("'reproducibility.deterministic_algorithms' must be boolean true.")
    if repro.get("hash_algorithm") != "sha256":
        raise ConfigValidationError("'reproducibility.hash_algorithm' must be 'sha256'.")
    if repro.get("immutable_artifacts") is not True:
        raise ConfigValidationError("'reproducibility.immutable_artifacts' must be boolean true.")

    languages = config["languages"]
    if not isinstance(languages, list) or len(languages) == 0:
        raise ConfigValidationError("'languages' must be a non-empty list.")
    codes: List[str] = []
    for lang in languages:
        if not isinstance(lang, dict) or not isinstance(lang.get("code"), str):
            raise ConfigValidationError("Each language entry must be a mapping with a string 'code'.")
        codes.append(lang["code"])
    for required_lang in ("en", "hi", "gu"):
        if required_lang not in codes:
            raise ConfigValidationError(f"Missing required language code: '{required_lang}'")

    return config


def load_and_validate_config(config_path: Path) -> Dict[str, Any]:
    """Load YAML file using yaml.safe_load and validate its schema."""
    if yaml is None:
        raise ImportError(
            "PyYAML is required for YAML parsing (yaml.safe_load). "
            "Install pyyaml>=6.0 before running config loading."
        )
    if not config_path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    raw_text = config_path.read_text(encoding="utf-8")
    parsed = yaml.safe_load(raw_text)
    return validate_project_config(parsed)

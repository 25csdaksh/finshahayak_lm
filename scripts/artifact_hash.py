"""SHA-256 artifact hashing and manifest verification utilities."""

import hashlib
import re
from pathlib import Path
from typing import Any, Dict

_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def compute_sha256(file_path: Path, chunk_size: int = 8192) -> str:
    """Compute hex SHA-256 digest of a file."""
    hasher = hashlib.sha256()
    with file_path.open("rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()


def write_sha256_manifest(file_path: Path) -> Path:
    """Write a .sha256 sidecar manifest for the given file."""
    digest = compute_sha256(file_path)
    manifest_path = file_path.with_suffix(file_path.suffix + ".sha256")
    manifest_path.write_text(f"{digest}  {file_path.name}\n", encoding="utf-8")
    return manifest_path


def verify_sha256(file_path: Path, expected_digest: str) -> bool:
    """Verify that a file matches the expected SHA-256 hex digest."""
    if not file_path.is_file():
        return False
    actual = compute_sha256(file_path)
    return actual.lower() == expected_digest.strip().lower()


def verify_sha256_manifest(artifact_path: Path, manifest_path: Path | None = None) -> Dict[str, Any]:
    """
    Verify an artifact against its .sha256 manifest file.

    Returns a structured dictionary with verification status and details.
    Never silently accepts missing, malformed, or mismatched artifacts.
    """
    resolved_manifest = manifest_path or artifact_path.with_suffix(artifact_path.suffix + ".sha256")
    result: Dict[str, Any] = {
        "valid": False,
        "status": "error",
        "artifact_path": str(artifact_path),
        "manifest_path": str(resolved_manifest),
        "expected_sha256": None,
        "actual_sha256": None,
        "error": None,
    }

    if not artifact_path.is_file():
        result["status"] = "missing_artifact"
        result["error"] = f"Artifact not found: {artifact_path}"
        return result

    if not resolved_manifest.is_file():
        result["status"] = "missing_manifest"
        result["error"] = f"Manifest not found: {resolved_manifest}"
        return result

    content = resolved_manifest.read_text(encoding="utf-8").strip()
    if not content:
        result["status"] = "malformed_manifest"
        result["error"] = "Manifest file is empty."
        return result

    parts = content.split()
    expected_hash = parts[0]
    if not _SHA256_RE.match(expected_hash):
        result["status"] = "malformed_manifest"
        result["error"] = f"Invalid SHA-256 digest format in manifest: '{expected_hash}'"
        return result

    actual_hash = compute_sha256(artifact_path)
    result["expected_sha256"] = expected_hash.lower()
    result["actual_sha256"] = actual_hash.lower()

    if actual_hash.lower() != expected_hash.lower():
        result["status"] = "hash_mismatch"
        result["error"] = "Artifact SHA-256 does not match manifest."
        return result

    result["valid"] = True
    result["status"] = "ok"
    return result

"""Tests for FinSahayakLM V2 Phase 255: Trusted Rights Evidence Registry."""
from __future__ import annotations

from pathlib import Path

import pytest

from data.rights_registry import TrustedRightsRegistry


def test_registry_missing_and_fake_ref_rejected(tmp_path: Path) -> None:
    reg = TrustedRightsRegistry(tmp_path / "missing.jsonl")
    assert reg.lookup_verified_evidence("EV-1") is None

    with pytest.raises(ValueError):
        reg.register_pending_evidence("EV-1", "S1", "author_log", "FAKE", "PROJECT_OWNED")


def test_registry_lifecycle_auth_hash_expiry_and_revocation(tmp_path: Path) -> None:
    reg = TrustedRightsRegistry(tmp_path / "registry.jsonl")
    reg.register_pending_evidence(
        evidence_id="EV-1",
        source_id="S1",
        evidence_type="original_authorship",
        artifact_ref="docs/author-log-1.md",
        rights_basis="PROJECT_OWNED",
        allow_training=True,
        record_id="PILOT-EN-001",
        content_hash="abc123",
        expiration_date="2027-01-01",
    )
    assert reg.lookup_verified_evidence("EV-1") is None

    with pytest.raises(PermissionError):
        reg.verify_evidence("EV-1", "unauthorized_user", "TRAINING_ALLOWED")

    reg.verify_evidence("EV-1", "owner_1", "TRAINING_ALLOWED", notes="Verified")
    assert reg.lookup_verified_evidence("EV-1", record_id="PILOT-EN-001", content_hash="abc123") is not None
    assert reg.lookup_verified_evidence("EV-1", record_id="PILOT-EN-001", content_hash="wrong_hash") is None
    assert reg.lookup_verified_evidence("EV-1", as_of_date="2028-01-01") is None

    reg.verify_evidence("EV-1", "owner_1", "REVOKED", notes="Superseded")
    assert reg.lookup_verified_evidence("EV-1") is None


def test_registry_tampering_and_corruption_fail_closed(tmp_path: Path) -> None:
    reg_path = tmp_path / "registry.jsonl"
    reg = TrustedRightsRegistry(reg_path)
    reg.register_pending_evidence("EV-2", "S1", "author_log", "docs/log.md", "PROJECT_OWNED", allow_training=True)
    reg.verify_evidence("EV-2", "owner_1", "TRAINING_ALLOWED")
    assert reg.verify_chain_integrity() is True
    assert reg.lookup_verified_evidence("EV-2") is not None

    # Tamper with the first line
    text = reg_path.read_text(encoding="utf-8").replace("docs/log.md", "docs/tampered.md")
    reg_path.write_text(text, encoding="utf-8")
    assert reg.verify_chain_integrity() is False
    assert reg.lookup_verified_evidence("EV-2") is None

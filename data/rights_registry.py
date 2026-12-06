"""Phase 255: Append-only Trusted Rights Evidence Registry."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, FrozenSet, Optional

from data.source_registry import RightsEvidence

_INVALID_REFS = frozenset({"PLACEHOLDER", "FAKE", "TEST", "TBD", "N/A", "NONE", "UNKNOWN", "DUMMY"})
DEFAULT_AUTHORIZED_VERIFIERS: FrozenSet[str] = frozenset({"owner_1", "legal_reviewer_1"})


class TrustedRightsRegistry:
    """Append-only JSONL registry for rights evidence; fails closed when missing."""

    def __init__(self, registry_path: Path = Path("reports/rights_evidence_registry.jsonl")) -> None:
        self.registry_path = registry_path

    def register_pending_evidence(
        self,
        evidence_id: str,
        source_id: str,
        evidence_type: str,
        artifact_ref: str,
        rights_basis: str,
        allow_training: bool = False,
        record_id: str = "",
        content_hash: str = "",
        expiration_date: str = "",
    ) -> Dict[str, Any]:
        ref = artifact_ref.strip()
        if not ref or ref.upper() in _INVALID_REFS:
            raise ValueError(f"Invalid or placeholder artifact_ref: {artifact_ref!r}")
        entry = {
            "event": "REGISTER_PENDING",
            "evidence_id": evidence_id.strip(),
            "source_id": source_id.strip(),
            "evidence_type": evidence_type.strip(),
            "artifact_ref": ref,
            "rights_basis": rights_basis.strip(),
            "allow_training": bool(allow_training),
            "record_id": record_id.strip(),
            "content_hash": content_hash.strip(),
            "expiration_date": expiration_date.strip(),
            "rights_status": "PERMISSION_PENDING",
            "human_verified": False,
            "verifier_id": "",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._append(entry)
        return entry

    def verify_evidence(
        self,
        evidence_id: str,
        verifier_id: str,
        decision: str,
        notes: str = "",
        authorized_verifiers: FrozenSet[str] = DEFAULT_AUTHORIZED_VERIFIERS,
    ) -> Dict[str, Any]:
        vid = verifier_id.strip()
        if vid not in authorized_verifiers:
            raise PermissionError(f"Unauthorized verifier: {verifier_id!r}")
        if decision not in ("TRAINING_ALLOWED", "RETRIEVAL_ALLOWED", "REJECTED", "REVOKED"):
            raise ValueError(f"Invalid verification decision: {decision}")

        latest = self._get_latest_raw(evidence_id)
        if latest is None:
            raise KeyError(f"Evidence not found: {evidence_id}")

        updated = {k: v for k, v in latest.items() if k not in ("prev_hash", "entry_hash")}
        updated.update(
            {
                "event": f"VERIFY_{decision}",
                "rights_status": decision,
                "human_verified": decision in ("TRAINING_ALLOWED", "RETRIEVAL_ALLOWED"),
                "verifier_id": vid,
                "notes": notes,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )
        self._append(updated)
        return updated

    def lookup_verified_evidence(
        self,
        evidence_id: str,
        record_id: str = "",
        content_hash: str = "",
        as_of_date: str = "2026-12-06",
    ) -> Optional[RightsEvidence]:
        """Fail closed (return None) if registry missing, tampered, unverified, revoked, expired, or mismatched."""
        if not self.registry_path.exists():
            return None
        if not self.verify_chain_integrity():
            return None
        row = self._get_latest_raw(evidence_id)
        if row is None or not row.get("human_verified"):
            return None
        if row.get("rights_status") != "TRAINING_ALLOWED":
            return None
        exp = row.get("expiration_date", "")
        if exp and exp < as_of_date:
            return None
        if row.get("record_id") and record_id and row["record_id"] != record_id:
            return None
        if row.get("content_hash") and content_hash and row["content_hash"] != content_hash:
            return None

        return RightsEvidence(
            source_id=row["source_id"],
            rights_status=row["rights_status"],
            evidence_ref=row["artifact_ref"],
            human_verified=True,
            reviewer_id=row["verifier_id"],
            verification_date=row["timestamp"],
            expiration_date=exp,
            allow_training=bool(row.get("allow_training", False)),
        )

    def _get_latest_raw(self, evidence_id: str) -> Optional[Dict[str, Any]]:
        if not self.registry_path.exists():
            return None
        latest: Optional[Dict[str, Any]] = None
        for line in self.registry_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                item = json.loads(line)
                if item.get("evidence_id") == evidence_id:
                    latest = item
        return latest

    def verify_chain_integrity(self) -> bool:
        """Verify local hash chain; returns False on corruption or tampering."""
        if not self.registry_path.exists():
            return False
        prev = "GENESIS"
        try:
            for line in self.registry_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                item = json.loads(line)
                stored_hash = item.get("entry_hash", "")
                if item.get("prev_hash") != prev:
                    return False
                payload = {k: v for k, v in item.items() if k != "entry_hash"}
                expected = hashlib.sha256(
                    json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
                ).hexdigest()
                if stored_hash != expected:
                    return False
                prev = stored_hash
        except Exception:
            return False
        return True

    def _append(self, entry: Dict[str, Any]) -> None:
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        prev = "GENESIS"
        if self.registry_path.exists():
            lines = [l for l in self.registry_path.read_text(encoding="utf-8").splitlines() if l.strip()]
            if lines:
                prev = json.loads(lines[-1]).get("entry_hash", "GENESIS")
        chained = dict(entry)
        chained["prev_hash"] = prev
        chained["entry_hash"] = hashlib.sha256(
            json.dumps(chained, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        with self.registry_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(chained, ensure_ascii=False) + "\n")

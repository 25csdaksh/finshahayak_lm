"""Phase 141: Model Registry & Release Lifecycle Management."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

LIFECYCLE_STATUSES = (
    "DEVELOPMENT",
    "UNTRAINED",
    "TRAINING",
    "TRAINED_UNQUALIFIED",
    "EVALUATED",
    "QUALIFIED",
    "RELEASED",
    "DEPRECATED",
)


@dataclass(frozen=True)
class ModelRegistryEntry:
    model_id: str
    version: str
    exact_params: int
    tokenizer_version: str
    dataset_manifest_hash: str
    lifecycle_status: str = "UNTRAINED"
    known_limitations: str = "Untrained random initialization; 0 approved corpus records."


def can_promote_to_released(entry: ModelRegistryEntry, evaluation_passed: bool) -> Dict[str, object]:
    """Prevent promoting untrained or unqualified checkpoints to RELEASED."""
    if entry.lifecycle_status not in ("EVALUATED", "QUALIFIED"):
        return {
            "allowed": False,
            "reason": f"CANNOT_RELEASE_FROM_STATUS:{entry.lifecycle_status}",
        }
    if not evaluation_passed:
        return {"allowed": False, "reason": "EVALUATION_NOT_PASSED"}
    if not entry.dataset_manifest_hash.strip():
        return {"allowed": False, "reason": "MISSING_DATASET_MANIFEST_HASH"}
    return {"allowed": True, "reason": "QUALIFIED_FOR_RELEASE"}

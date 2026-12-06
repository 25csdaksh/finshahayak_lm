"""Human authoring operations, assignment validation, coverage matrix, and readiness policy."""

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import yaml

from data.original_content import OriginalContentSubmission
from data.schema import ALLOWED_LANGUAGES, DatasetRecord


class AuthoringOpsError(ValueError):
    """Raised when contributor or assignment metadata is invalid."""


@dataclass
class ContributorRecord:
    contributor_id: str  # Pseudonymous ID only; no unnecessary PII
    authorship_declaration: bool
    rights_declaration: bool
    registered_date: str

    def validate(self) -> None:
        if not self.contributor_id.strip():
            raise AuthoringOpsError("contributor_id must be non-empty.")
        if not self.authorship_declaration or not self.rights_declaration:
            raise AuthoringOpsError("Contributor must sign both authorship and rights declarations.")


def load_assignments(path: Path) -> List[Dict[str, Any]]:
    """Load and validate authoring assignments from YAML."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assignments = data.get("assignments", []) if isinstance(data, dict) else []
    for item in assignments:
        validate_assignment(item)
    return assignments


def validate_assignment(item: Dict[str, Any]) -> None:
    """Validate required fields on an authoring assignment."""
    required = [
        "assignment_id",
        "topic",
        "domain",
        "language",
        "learning_objective",
        "intended_audience",
        "required_coverage",
        "accuracy_requirements",
        "source_reference_requirements",
        "copyright_originality_instructions",
        "suggested_length_words",
        "review_checklist",
    ]
    for key in required:
        if key not in item or not item[key]:
            raise AuthoringOpsError(f"Assignment missing required field: '{key}'")
    if item["language"] not in ALLOWED_LANGUAGES:
        raise AuthoringOpsError(f"Unsupported assignment language: '{item['language']}'")


def build_coverage_matrix(
    assignments: List[Dict[str, Any]],
    submissions: List[OriginalContentSubmission],
) -> Dict[str, Any]:
    """Build coverage matrix across languages, domains, and review outcomes."""
    return {
        "planned_assignments_count": len(assignments),
        "planned_languages": dict(Counter(a["language"] for a in assignments)),
        "planned_domains": dict(Counter(a["domain"] for a in assignments)),
        "actual_submissions_count": len(submissions),
        "actual_languages": dict(Counter(s.language for s in submissions)),
        "actual_domains": dict(Counter(s.domain for s in submissions)),
        "actual_review_outcomes": dict(Counter(s.approval_status for s in submissions)),
    }


def assess_readiness(approved_records: List[DatasetRecord]) -> Dict[str, Any]:
    """
    Evidence-based readiness assessment distinguishing tokenizer experimentation
    from model pretraining readiness.
    """
    n_records = len(approved_records)
    total_chars = sum(len(r.normalized_text) for r in approved_records)
    langs = set(r.language for r in approved_records)
    return {
        "approved_records": n_records,
        "total_normalized_chars": total_chars,
        "languages_present": sorted(langs),
        "ready_for_tokenizer_experimentation": n_records >= 500 and len(langs) == 3,
        "ready_for_pretraining": False,
        "reason": (
            "0 approved records; pilot is PLANNED, not COMPLETED."
            if n_records == 0
            else "Insufficient volume for scratch pretraining."
        ),
    }

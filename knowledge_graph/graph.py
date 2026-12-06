"""Phase 54: Lightweight provenance-tracked finance knowledge graph."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Dict, List, Optional

VALID_REL_TYPES = (
    "IS_A",
    "REQUIRES",
    "EXPLAINS",
    "RELATED_TO",
    "HAS_RISK",
    "CALCULATED_USING",
    "REGULATED_BY",
)


@dataclass(frozen=True)
class Entity:
    entity_id: str
    name: str
    entity_type: str  # Concept | Institution | Product | Risk | Calculation
    language: str = "en"


@dataclass(frozen=True)
class Relationship:
    source_id: str
    target_id: str
    rel_type: str
    source_evidence: str
    verified: bool = False
    rights_status: str = "PENDING_OWNER_REVIEW"


class FinanceKnowledgeGraph:
    """In-memory knowledge graph with entity deduplication and provenance."""

    def __init__(self) -> None:
        self.entities: Dict[str, Entity] = {}
        self.relationships: List[Relationship] = []

    def add_entity(self, entity: Entity) -> None:
        key = entity.entity_id.strip().upper()
        if key not in self.entities:
            self.entities[key] = entity

    def add_relationship(self, rel: Relationship) -> None:
        if rel.rel_type not in VALID_REL_TYPES:
            raise ValueError(f"Unsupported relationship type: {rel.rel_type}")
        src = rel.source_id.strip().upper()
        tgt = rel.target_id.strip().upper()
        if src not in self.entities or tgt not in self.entities:
            raise KeyError("Both source_id and target_id must exist in graph")
        self.relationships.append(rel)

    def query_neighbors(self, entity_id: str, verified_only: bool = False) -> List[Relationship]:
        key = entity_id.strip().upper()
        return [
            r
            for r in self.relationships
            if (r.source_id.upper() == key or r.target_id.upper() == key)
            and (not verified_only or r.verified)
        ]

    def export_json(self) -> str:
        return json.dumps(
            {
                "entities": [asdict(e) for e in self.entities.values()],
                "relationships": [asdict(r) for r in self.relationships],
            },
            indent=2,
        )

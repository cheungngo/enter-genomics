"""Execution witness and provenance contracts (L7 — Provenance, FMAP-INV-017)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from enter_fmap.exceptions import ProvenanceError


@dataclass(frozen=True)
class ExecutionWitness:
    """Verifiable witness of an executed computational step."""

    witness_id: str
    operation: str
    executed: bool = False
    details: str = ""
    artifact_sha256: str | None = None

    def __post_init__(self) -> None:
        if not self.witness_id.strip():
            raise ProvenanceError("ExecutionWitness.witness_id must be non-empty.")
        if not self.operation.strip():
            raise ProvenanceError("ExecutionWitness.operation must be non-empty.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "witness_id": self.witness_id,
            "operation": self.operation,
            "executed": self.executed,
            "details": self.details,
            "artifact_sha256": self.artifact_sha256,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ExecutionWitness":
        return cls(
            witness_id=str(data["witness_id"]),
            operation=str(data["operation"]),
            executed=bool(data.get("executed", False)),
            details=str(data.get("details", "")),
            artifact_sha256=data.get("artifact_sha256"),
        )


@dataclass(frozen=True)
class ProvenanceRecord:
    """Traceable ancestry and evidence-source record."""

    source_revision: str | None = None
    execution_witnesses: tuple[ExecutionWitness, ...] = ()
    artifact_hashes: tuple[str, ...] = ()
    parent_record_ids: tuple[str, ...] = ()
    evidence_sources: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_revision": self.source_revision,
            "execution_witnesses": [w.to_dict() for w in self.execution_witnesses],
            "artifact_hashes": list(self.artifact_hashes),
            "parent_record_ids": list(self.parent_record_ids),
            "evidence_sources": list(self.evidence_sources),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ProvenanceRecord":
        return cls(
            source_revision=data.get("source_revision"),
            execution_witnesses=tuple(
                ExecutionWitness.from_dict(w) for w in data.get("execution_witnesses", ())
            ),
            artifact_hashes=tuple(data.get("artifact_hashes", ())),
            parent_record_ids=tuple(data.get("parent_record_ids", ())),
            evidence_sources=tuple(data.get("evidence_sources", ())),
        )

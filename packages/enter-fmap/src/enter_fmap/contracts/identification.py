"""Partial identification and observational equivalence contracts (L4 — Identification)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_fmap.exceptions import EquivalenceContractError


class IdentificationStatus(str, Enum):
    POINT_IDENTIFIED = "point_identified"
    PARTIALLY_IDENTIFIED = "partially_identified"
    NON_IDENTIFIED = "non_identified"
    MODEL_DEPENDENT = "model_dependent"
    INCONCLUSIVE = "inconclusive"
    NOT_ASSESSED = "not_assessed"


class EquivalenceKind(str, Enum):
    EXACT_OBSERVATIONAL = "exact_observational"
    APPROXIMATE_SIMILARITY = "approximate_similarity"


@dataclass(frozen=True)
class EquivalenceWitness:
    """Lossless record of exact observational equivalence or non-transitive approximate similarity."""

    witness_id: str
    kind: EquivalenceKind
    original_members: tuple[str, ...]
    representation_scope: str
    transitivity_assumed: bool = False
    assumptions: tuple[str, ...] = ()
    unresolved_attribution: bool = True

    def __post_init__(self) -> None:
        if not self.witness_id.strip():
            raise EquivalenceContractError("EquivalenceWitness.witness_id must be non-empty.")
        if not self.original_members:
            raise EquivalenceContractError(
                "EquivalenceWitness must preserve original_members without silent loss (FMAP-INV-013)."
            )
        if self.kind is EquivalenceKind.APPROXIMATE_SIMILARITY and self.transitivity_assumed:
            raise EquivalenceContractError(
                "Approximate similarity must not silently assume transitivity (FMAP-INV-012)."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "witness_id": self.witness_id,
            "kind": self.kind.value,
            "original_members": list(self.original_members),
            "representation_scope": self.representation_scope,
            "transitivity_assumed": self.transitivity_assumed,
            "assumptions": list(self.assumptions),
            "unresolved_attribution": self.unresolved_attribution,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EquivalenceWitness":
        return cls(
            witness_id=str(data["witness_id"]),
            kind=EquivalenceKind(data["kind"]),
            original_members=tuple(data.get("original_members", ())),
            representation_scope=str(data.get("representation_scope", "")),
            transitivity_assumed=bool(data.get("transitivity_assumed", False)),
            assumptions=tuple(data.get("assumptions", ())),
            unresolved_attribution=bool(data.get("unresolved_attribution", True)),
        )


@dataclass(frozen=True)
class IdentificationAssessment:
    """Explicit representation of point vs partial vs non-identification."""

    status: IdentificationStatus = IdentificationStatus.NOT_ASSESSED
    point_identified: bool | None = None
    identified_set: tuple[str, ...] = ()
    equivalence_witnesses: tuple[EquivalenceWitness, ...] = ()
    model_assumptions: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.status is IdentificationStatus.POINT_IDENTIFIED and self.point_identified is False:
            raise EquivalenceContractError("POINT_IDENTIFIED status conflicts with point_identified=False.")
        if self.status in (IdentificationStatus.PARTIALLY_IDENTIFIED, IdentificationStatus.NON_IDENTIFIED):
            if self.point_identified is True:
                raise EquivalenceContractError(
                    f"{self.status.value} cannot set point_identified=True (FMAP-INV-009)."
                )
        if len(self.identified_set) > 1 and self.point_identified is True:
            raise EquivalenceContractError(
                "An identified set with multiple elements cannot be promoted to point_identified=True."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "point_identified": self.point_identified,
            "identified_set": list(self.identified_set),
            "equivalence_witnesses": [w.to_dict() for w in self.equivalence_witnesses],
            "model_assumptions": list(self.model_assumptions),
            "limitations": list(self.limitations),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "IdentificationAssessment":
        return cls(
            status=IdentificationStatus(data.get("status", "not_assessed")),
            point_identified=data.get("point_identified"),
            identified_set=tuple(data.get("identified_set", ())),
            equivalence_witnesses=tuple(
                EquivalenceWitness.from_dict(w) for w in data.get("equivalence_witnesses", ())
            ),
            model_assumptions=tuple(data.get("model_assumptions", ())),
            limitations=tuple(data.get("limitations", ())),
        )

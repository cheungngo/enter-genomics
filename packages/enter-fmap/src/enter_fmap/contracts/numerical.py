"""Numerical representation assessment contract (L3 — Execution, FMAP-INV-004, FMAP-INV-022)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_fmap.exceptions import NumericalContractError


class MatrixPropertyStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    RANK_DEFICIENT_VALID = "rank_deficient_valid"
    MODIFIED = "modified"
    UNMODIFIED = "unmodified"
    UNASSESSED = "unassessed"
    NOT_APPLICABLE = "not_applicable"


@dataclass(frozen=True)
class NumericalAssessment:
    """Explicit separation of numerical representation validity from scientific adequacy."""

    status: str = "not_assessed"
    representation_status: MatrixPropertyStatus = MatrixPropertyStatus.UNASSESSED
    symmetry_status: MatrixPropertyStatus = MatrixPropertyStatus.UNASSESSED
    definiteness_status: MatrixPropertyStatus = MatrixPropertyStatus.UNASSESSED
    rank_status: MatrixPropertyStatus = MatrixPropertyStatus.UNASSESSED
    conditioning_status: MatrixPropertyStatus = MatrixPropertyStatus.UNASSESSED
    modification_status: MatrixPropertyStatus = MatrixPropertyStatus.UNMODIFIED
    original_artifact_identity: str | None = None
    transformed_artifact_identity: str | None = None
    transformation_witnesses: tuple[str, ...] = ()
    scientific_compatibility_status: str = "unassessed"
    rank: int | None = None
    dimension: int | None = None
    min_eigenvalue: float | None = None
    condition_number: float | None = None
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.modification_status is MatrixPropertyStatus.MODIFIED:
            if not self.original_artifact_identity:
                raise NumericalContractError(
                    "Modified numerical representation must retain original_artifact_identity (FMAP-INV-004)."
                )
            if not self.transformation_witnesses:
                raise NumericalContractError(
                    "Modified numerical representation must record transformation_witnesses (FMAP-INV-004)."
                )
            if self.scientific_compatibility_status == "established_by_repair":
                raise NumericalContractError(
                    "Numerical repair cannot establish scientific compatibility (FMAP-INV-022)."
                )

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "representation_status": self.representation_status.value,
            "symmetry_status": self.symmetry_status.value,
            "definiteness_status": self.definiteness_status.value,
            "rank_status": self.rank_status.value,
            "conditioning_status": self.conditioning_status.value,
            "modification_status": self.modification_status.value,
            "original_artifact_identity": self.original_artifact_identity,
            "transformed_artifact_identity": self.transformed_artifact_identity,
            "transformation_witnesses": list(self.transformation_witnesses),
            "scientific_compatibility_status": self.scientific_compatibility_status,
            "rank": self.rank,
            "dimension": self.dimension,
            "min_eigenvalue": self.min_eigenvalue,
            "condition_number": self.condition_number,
            "limitations": list(self.limitations),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "NumericalAssessment":
        return cls(
            status=str(data.get("status", "not_assessed")),
            representation_status=MatrixPropertyStatus(data.get("representation_status", "unassessed")),
            symmetry_status=MatrixPropertyStatus(data.get("symmetry_status", "unassessed")),
            definiteness_status=MatrixPropertyStatus(data.get("definiteness_status", "unassessed")),
            rank_status=MatrixPropertyStatus(data.get("rank_status", "unassessed")),
            conditioning_status=MatrixPropertyStatus(data.get("conditioning_status", "unassessed")),
            modification_status=MatrixPropertyStatus(data.get("modification_status", "unmodified")),
            original_artifact_identity=data.get("original_artifact_identity"),
            transformed_artifact_identity=data.get("transformed_artifact_identity"),
            transformation_witnesses=tuple(data.get("transformation_witnesses", ())),
            scientific_compatibility_status=str(data.get("scientific_compatibility_status", "unassessed")),
            rank=data.get("rank"),
            dimension=data.get("dimension"),
            min_eigenvalue=data.get("min_eigenvalue"),
            condition_number=data.get("condition_number"),
            limitations=tuple(data.get("limitations", ())),
        )

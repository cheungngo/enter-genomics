"""Calibration and uncertainty scope contract (L5 — Calibration, FMAP-INV-010, FMAP-INV-016)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_fmap.exceptions import ScientificInvariantError


class CalibrationStatus(str, Enum):
    NOT_ASSESSED = "not_assessed"
    SIMULATION_ONLY = "simulation_only"
    EMPIRICALLY_EVALUATED = "empirically_evaluated"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class CalibrationAssessment:
    """Separates model-based credible probabilities from frequentist coverage guarantees."""

    status: CalibrationStatus = CalibrationStatus.NOT_ASSESSED
    coverage_guarantee: str | None = None
    evidence_refs: tuple[str, ...] = ()
    credible_set_probability: float | None = None
    scope: str = "unspecified"
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.coverage_guarantee is not None and not self.evidence_refs:
            raise ScientificInvariantError(
                "A coverage_guarantee cannot be claimed without supporting evidence_refs (FMAP-INV-016)."
            )
        if self.status is CalibrationStatus.NOT_ASSESSED and self.coverage_guarantee is not None:
            raise ScientificInvariantError(
                "NOT_ASSESSED calibration cannot declare a coverage_guarantee (FMAP-INV-010)."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "coverage_guarantee": self.coverage_guarantee,
            "evidence_refs": list(self.evidence_refs),
            "credible_set_probability": self.credible_set_probability,
            "scope": self.scope,
            "limitations": list(self.limitations),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CalibrationAssessment":
        return cls(
            status=CalibrationStatus(data.get("status", "not_assessed")),
            coverage_guarantee=data.get("coverage_guarantee"),
            evidence_refs=tuple(data.get("evidence_refs", ())),
            credible_set_probability=data.get("credible_set_probability"),
            scope=str(data.get("scope", "unspecified")),
            limitations=tuple(data.get("limitations", ())),
        )

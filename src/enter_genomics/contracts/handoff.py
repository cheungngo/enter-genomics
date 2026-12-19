"""Cross-study handoff contracts and canonical biological axis identities (ENTER-SIS 4.0)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.version import BAR_INCREMENT


class BiologicalAxis(str, Enum):
    """Stable biological axis identifiers decoupled from study-local arm numbers."""

    AXIS_NAD_SALVAGE = "AXIS_NAD_SALVAGE"
    AXIS_GLUTAMATERGIC_PLASTICITY = "AXIS_GLUTAMATERGIC_PLASTICITY"
    AXIS_VASCULAR_7Q22 = "AXIS_VASCULAR_7Q22"
    AXIS_AMPK_SIRT1 = "AXIS_AMPK_SIRT1"
    AXIS_INCRETIN_GLYCAEMIA = "AXIS_INCRETIN_GLYCAEMIA"
    AXIS_GLIAL_HOMEOSTASIS = "AXIS_GLIAL_HOMEOSTASIS"
    AXIS_KENNEDY_PC = "AXIS_KENNEDY_PC"


PROHIBITED_HANDOFF_KEYS: frozenset[str] = frozenset({
    "high_cps_contraindicated_unbuffered_arm1",
    "clinical_contraindication",
    "proven_therapeutic_target",
    "treatment_stratum_established",
})


@dataclass(frozen=True)
class CrossStudyHandoff:
    """Typed evidence-bearing handoff between studies (never bare gene lists or clinical Booleans)."""

    source_study: str
    target_study: str
    entity: str
    axis: BiologicalAxis
    evidence_type: str
    independent_donors: int | None
    result: dict[str, Any]
    status: str
    permitted_use: tuple[str, ...]
    prohibited_use: tuple[str, ...]
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ScientificInvariantError("HANDOFF_POLICY_VIOLATION", "BAR_INCREMENT must remain 0 in CrossStudyHandoff.")
        forbidden_found = PROHIBITED_HANDOFF_KEYS.intersection(self.result.keys())
        if forbidden_found:
            raise ScientificInvariantError("HANDOFF_POLICY_VIOLATION", 
                f"Prohibited clinical/unsupported handoff field(s) detected: {sorted(forbidden_found)}"
            )
        if not self.prohibited_use:
            raise ScientificInvariantError("HANDOFF_POLICY_VIOLATION", "CrossStudyHandoff must declare explicit prohibited_use boundaries.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_study": self.source_study,
            "target_study": self.target_study,
            "entity": self.entity,
            "axis": self.axis.value,
            "evidence_type": self.evidence_type,
            "independent_donors": self.independent_donors,
            "result": dict(self.result),
            "status": self.status,
            "permitted_use": list(self.permitted_use),
            "prohibited_use": list(self.prohibited_use),
            "bar_increment": self.bar_increment,
        }

"""SHIELD-R6 Transfer-Cert observation-fibre and partial-identification assessments for ENTER-SHIELD."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

from enter_genomics.contracts.results import IdentificationState
from enter_genomics.version import BAR_INCREMENT


class ShieldIdentificationReason(str, Enum):
    SPECTRAL_INFORMATION_LOSS = "SPECTRAL_INFORMATION_LOSS"
    UNRESOLVED_EXTERNAL_DEPENDENCE = "UNRESOLVED_EXTERNAL_DEPENDENCE"
    NETWORK_ATTRIBUTION_AMBIGUITY = "NETWORK_ATTRIBUTION_AMBIGUITY"
    FEATURE_DISTRIBUTION_INSUFFICIENT = "FEATURE_DISTRIBUTION_INSUFFICIENT"
    REFERENCE_MISMATCH_UNRESOLVED = "REFERENCE_MISMATCH_UNRESOLVED"
    ENSEMBLE_COMPONENT_REDUNDANCY = "ENSEMBLE_COMPONENT_REDUNDANCY"
    SIGN_ORIENTATION_UNIDENTIFIED = "SIGN_ORIENTATION_UNIDENTIFIED"
    BOUNDARY_CONTEXT_UNAVAILABLE = "BOUNDARY_CONTEXT_UNAVAILABLE"


@dataclass(frozen=True, slots=True)
class TransferIdentificationAssessment:
    research_id: str
    target_id: str
    identification_state: IdentificationState
    reasons: tuple[ShieldIdentificationReason, ...]
    compatible_explanations: tuple[str, ...]
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "ENTER-SHIELD/TransferIdentificationAssessmentV1",
            "research_id": self.research_id,
            "target_id": self.target_id,
            "identification_state": self.identification_state.value,
            "reasons": [r.value for r in self.reasons],
            "compatible_explanations": list(self.compatible_explanations),
            "bar_increment": self.bar_increment,
        }


def assess_observation_fibre(
    *,
    research_id: str,
    target_id: str,
    compatible_target_values: Sequence[Any],
    reasons: Sequence[ShieldIdentificationReason] = (),
) -> TransferIdentificationAssessment:
    """Assess whether target g(theta) is constant on the compatible observation fibre F(y)."""
    uniq = list(dict.fromkeys(str(v) for v in compatible_target_values))
    if len(uniq) == 0:
        state = IdentificationState.UNIDENTIFIED
    elif len(uniq) == 1 and not reasons:
        state = IdentificationState.POINT_IDENTIFIED_UNDER_ASSUMPTIONS
    else:
        state = IdentificationState.PARTIALLY_IDENTIFIED if len(uniq) > 1 else IdentificationState.WEAKLY_IDENTIFIED
    return TransferIdentificationAssessment(
        research_id=research_id,
        target_id=target_id,
        identification_state=state,
        reasons=tuple(reasons),
        compatible_explanations=tuple(uniq),
    )

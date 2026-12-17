"""Platform-wide promotion policy and ADR-005 experimental quarantine (EG-035)."""

from __future__ import annotations

from dataclasses import dataclass

from enter_genomics.contracts.results import ObservationState, ScientificResultV3


class GovernancePromotionError(PermissionError):
    """Raised when a result violates platform promotion rules."""


@dataclass(frozen=True)
class PromotionPolicy:
    allow_experimental: bool = False
    allow_unvalidated_reference: bool = False
    allow_missing_required_evidence: bool = False
    allow_implicit_causal_claims: bool = False

    def assert_confirmatory_eligible(self, result: ScientificResultV3) -> None:
        if result.bar_increment != 0:
            raise GovernancePromotionError("BAR_INCREMENT != 0 is forbidden.")
        if result.experimental and not self.allow_experimental:
            raise GovernancePromotionError(
                f"ADR-005 quarantine: experimental result {result.result_id!r} cannot enter confirmatory evidence."
            )
        if result.observation_state in {ObservationState.MISSING, ObservationState.FAILED, ObservationState.UNAVAILABLE} and not self.allow_missing_required_evidence:
            raise GovernancePromotionError(
                f"Missing/failed result {result.result_id!r} ({result.observation_state.value}) cannot be promoted."
            )

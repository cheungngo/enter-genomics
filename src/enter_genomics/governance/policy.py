"""Platform-wide promotion policy and ADR-005 experimental quarantine (EG-035 / PLAN-008)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from enter_genomics.contracts.results import (
    IdentificationState,
    ObservationState,
    ScientificResultV3,
    ValidationState,
)
from enter_genomics.contracts.validation_witness import ValidationWitness
from enter_genomics.version import BAR_INCREMENT


class GovernancePromotionError(PermissionError):
    """Raised when a result violates platform promotion rules."""


@dataclass(frozen=True)
class PromotionDecision:
    """Explainable promotion decision detailing satisfied, failed, and unresolved rules (PLAN-008)."""

    eligible: bool
    maximum_claim: str
    satisfied_rules: tuple[str, ...]
    failed_rules: tuple[str, ...]
    unresolved_rules: tuple[str, ...]
    evidence_ids: tuple[str, ...]
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "eligible": self.eligible,
            "maximum_claim": self.maximum_claim,
            "satisfied_rules": list(self.satisfied_rules),
            "failed_rules": list(self.failed_rules),
            "unresolved_rules": list(self.unresolved_rules),
            "evidence_ids": list(self.evidence_ids),
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True)
class PromotionPolicy:
    allow_experimental: bool = False
    allow_unvalidated_reference: bool = False
    allow_missing_required_evidence: bool = False
    allow_implicit_causal_claims: bool = False
    require_verified_replication: bool = False

    def evaluate_promotion(
        self,
        result: ScientificResultV3,
        *,
        validation_witness: ValidationWitness | None = None,
        required_diagnostics: Mapping[str, bool] | None = None,
        replication_verified: bool | None = None,
        proposed_claim_level: str = "associative",
        evidence_ids: Sequence[str] = (),
    ) -> PromotionDecision:
        """Evaluate every promotion rule and return an explainable PromotionDecision."""
        satisfied: list[str] = []
        failed: list[str] = []
        unresolved: list[str] = []

        if result.bar_increment != 0:
            failed.append("INV-001: BAR_INCREMENT != 0 is forbidden.")
        else:
            satisfied.append("INV-001: BAR_INCREMENT == 0")

        if result.experimental and not self.allow_experimental:
            failed.append(f"ADR-005: experimental result {result.result_id!r} cannot enter confirmatory evidence.")
        else:
            satisfied.append("ADR-005: non-experimental or explicitly permitted")

        if result.observation_state in {
            ObservationState.MISSING,
            ObservationState.FAILED,
            ObservationState.UNAVAILABLE,
            ObservationState.NOT_RUN,
            ObservationState.NOT_REQUESTED,
            ObservationState.UNSUPPORTED,
        } and not self.allow_missing_required_evidence:
            failed.append(
                f"INV-002: observation_state={result.observation_state.value} cannot be promoted."
            )
        else:
            satisfied.append(f"OBS: observation_state={result.observation_state.value}")

        if not self.allow_unvalidated_reference:
            if result.validation_state is ValidationState.REFERENCE_COMPARED:
                if validation_witness is not None and not validation_witness.verify_tolerances():
                    failed.append("PLAN-009: ValidationWitness failed tolerance checks for REFERENCE_COMPARED.")
                else:
                    satisfied.append("VAL: validation_state=REFERENCE_COMPARED")
            elif result.validation_state in {
                ValidationState.ANALYTICALLY_VERIFIED,
                ValidationState.CALIBRATED_WITHIN_SCOPE,
            }:
                satisfied.append(f"VAL: validation_state={result.validation_state.value}")
            elif result.validation_state in {ValidationState.NOT_VALIDATED, ValidationState.COMPUTED_UNVALIDATED}:
                unresolved.append(
                    f"PLAN-008: validation_state={result.validation_state.value} lacks reference validation."
                )

        if proposed_claim_level.lower() in {"causal", "causal_under_assumptions", "mechanistic"}:
            if not self.allow_implicit_causal_claims and result.identification_state in {
                IdentificationState.UNIDENTIFIED,
                IdentificationState.WEAKLY_IDENTIFIED,
                IdentificationState.NOT_APPLICABLE,
            }:
                failed.append(
                    f"PLAN-008: causal claim blocked by identification_state={result.identification_state.value}."
                )
            else:
                satisfied.append(f"ID: identification_state={result.identification_state.value}")

        if required_diagnostics:
            for dname, passed in sorted(required_diagnostics.items()):
                if passed:
                    satisfied.append(f"DIAG:{dname}=PASS")
                else:
                    failed.append(f"DIAG:{dname}=FAIL")

        if self.require_verified_replication:
            if replication_verified is True:
                satisfied.append("REP: independent replication verified")
            elif replication_verified is False:
                failed.append("REP: independent replication failed")
            else:
                unresolved.append("REP: independent replication status unresolved")

        eligible = len(failed) == 0 and (
            self.allow_unvalidated_reference or not any(r.startswith("PLAN-008: validation_state=") for r in unresolved)
        )
        if failed:
            max_claim = "NON_PROMOTABLE"
        elif result.identification_state is IdentificationState.POINT_IDENTIFIED_UNDER_ASSUMPTIONS:
            max_claim = "CAUSAL_UNDER_ASSUMPTIONS"
        elif result.identification_state is IdentificationState.PARTIALLY_IDENTIFIED:
            max_claim = "PARTIAL_IDENTIFICATION_WITHIN_SCOPE"
        elif unresolved:
            max_claim = "EXPLORATORY_ASSOCIATIVE"
        else:
            max_claim = "ASSOCIATIVE_WITHIN_SCOPE"

        return PromotionDecision(
            eligible=eligible,
            maximum_claim=max_claim,
            satisfied_rules=tuple(satisfied),
            failed_rules=tuple(failed),
            unresolved_rules=tuple(unresolved),
            evidence_ids=tuple(evidence_ids) if evidence_ids else (result.result_id,),
            bar_increment=BAR_INCREMENT,
        )

    def assert_confirmatory_eligible(
        self,
        result: ScientificResultV3,
        *,
        validation_witness: ValidationWitness | None = None,
        required_diagnostics: Mapping[str, bool] | None = None,
        proposed_claim_level: str = "associative",
    ) -> PromotionDecision:
        decision = self.evaluate_promotion(
            result,
            validation_witness=validation_witness,
            required_diagnostics=required_diagnostics,
            proposed_claim_level=proposed_claim_level,
        )
        if decision.failed_rules:
            raise GovernancePromotionError("; ".join(decision.failed_rules))
        if not self.allow_unvalidated_reference and not decision.eligible:
            raise GovernancePromotionError("; ".join(decision.unresolved_rules))
        return decision

"""MR-451, MR-452, MR-453–MR-460: Causal obligations, non-counting evidence, and Identification Closure Ledger."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from enter_mr.contracts.missingness import BAR_INCREMENT


class EvidenceContribution(str, Enum):
    """MR-452: Distinguishes evidence that counts toward a requirement from recorded non-counting context."""

    COUNTS_TOWARD_REQUIREMENT = "counts"
    SUPPORTING_CONTEXT = "context"
    RECORDED_NONCOUNTING = "recorded_noncounting"
    EXPLORATORY_ONLY = "exploratory_only"
    CONTRADICTORY = "contradictory"


class ObligationKind(str, Enum):
    """MR-453: Typed obligation categories separating operational checks from causal identification."""

    COMPUTATIONAL_CHECK = "computational_check"
    REFERENCE_PARITY = "reference_parity"
    STATISTICAL_CALIBRATION = "statistical_calibration"
    DESIGN_ASSUMPTION = "design_assumption"
    CAUSAL_IDENTIFICATION = "causal_identification"
    EMPIRICAL_REPLICATION = "empirical_replication"
    EXPERIMENTAL_HYPOTHESIS = "experimental_hypothesis"


class ObligationStatus(str, Enum):
    OPEN = "OPEN"
    BLOCKED = "BLOCKED"
    NOT_RUN = "NOT_RUN"
    UNDER_EVALUATION = "UNDER_EVALUATION"
    INCONCLUSIVE = "INCONCLUSIVE"
    SUPPORTED_WITHIN_SCOPE = "SUPPORTED_WITHIN_SCOPE"
    SATISFIED_WITHIN_SCOPE = "SATISFIED_WITHIN_SCOPE"
    CONTRADICTED = "CONTRADICTED"
    NOT_TESTABLE_FROM_AVAILABLE_DATA = "NOT_TESTABLE_FROM_AVAILABLE_DATA"
    REOPENED = "REOPENED"


@dataclass(frozen=True)
class CausalObligation:
    obligation_id: str
    kind: ObligationKind
    statement: str
    status: ObligationStatus
    testability: str
    supporting_evidence: tuple[str, ...] = ()
    nonclosing_evidence: tuple[str, ...] = ()
    claim_restriction: str = "MODEL_CONDITIONAL_ONLY"

    def to_dict(self) -> dict[str, Any]:
        return {
            "obligation_id": self.obligation_id,
            "kind": self.kind.value,
            "statement": self.statement,
            "status": self.status.value,
            "testability": self.testability,
            "supporting_evidence": list(self.supporting_evidence),
            "nonclosing_evidence": list(self.nonclosing_evidence),
            "claim_restriction": self.claim_restriction,
        }


@dataclass(frozen=True)
class OperationalCheckProgress:
    """Enumerable operational progress item (progress bars allowed ONLY for operational checks, MR-451)."""

    label: str
    completed: int
    total: int
    status: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "completed": self.completed,
            "total": self.total,
            "status": self.status,
        }


@dataclass(frozen=True)
class IdentificationClosureLedger:
    """MR-451: Separates enumerable operational checks from intrinsically unresolved causal assumptions.

    Never computes a misleading overall 'causal certainty percentage'.
    """

    operational_checks: tuple[OperationalCheckProgress, ...]
    obligations: tuple[CausalObligation, ...]
    noncounting_records: tuple[dict[str, Any], ...] = ()
    causal_interpretation: str = "MODEL_CONDITIONAL"
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("Standing invariant violated: BAR_INCREMENT must equal 0.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "identification_closure_ledger_v2",
            "causal_certainty_percentage_computed": False,
            "causal_interpretation": self.causal_interpretation,
            "bar_increment": self.bar_increment,
            "operational_checks": [c.to_dict() for c in self.operational_checks],
            "obligations": [o.to_dict() for o in self.obligations],
            "noncounting_records": list(self.noncounting_records),
        }


def build_default_obligations(
    *,
    overlap_verified: bool,
    reference_validated: bool,
    calibration_passed: bool,
    weak_iv_run: bool,
    independent_replications: int,
    has_heterogeneity_diagnostic: bool,
) -> tuple[CausalObligation, ...]:
    """Construct the structured OBL-01–OBL-10 causal obligation register (MR-453–MR-460)."""
    return (
        CausalObligation(
            obligation_id="OBL-01",
            kind=ObligationKind.CAUSAL_IDENTIFICATION,
            statement="Instruments affect the outcome only through permitted pathways (exclusion restriction).",
            status=ObligationStatus.NOT_TESTABLE_FROM_AVAILABLE_DATA,
            testability="NOT_FULLY_TESTABLE_FROM_CURRENT_DATA",
            supporting_evidence=("pleiotropy_sensitivity_frontier",) + (("heterogeneity_diagnostic",) if has_heterogeneity_diagnostic else ()),
            nonclosing_evidence=("large_f_statistic", "agreement_between_estimators", "successful_reference_comparison"),
            claim_restriction="MODEL_CONDITIONAL_ONLY",
        ),
        CausalObligation(
            obligation_id="OBL-02",
            kind=ObligationKind.CAUSAL_IDENTIFICATION,
            statement="Genetic instruments are independent of unmeasured exposure-outcome confounders.",
            status=ObligationStatus.NOT_TESTABLE_FROM_AVAILABLE_DATA,
            testability="REQUIRES_WITHIN_FAMILY_OR_DESIGN_CONTROL",
            nonclosing_evidence=("population_gwas_p_value",),
            claim_restriction="MODEL_CONDITIONAL_ONLY",
        ),
        CausalObligation(
            obligation_id="OBL-03",
            kind=ObligationKind.DESIGN_ASSUMPTION,
            statement="Exposure-outcome sample overlap and cross-trait covariance provenance are verified.",
            status=ObligationStatus.SATISFIED_WITHIN_SCOPE if overlap_verified else ObligationStatus.OPEN,
            testability="DESIGN_METADATA_OR_LDSC_INTERCEPT",
            claim_restriction="RESTRICT_UNCERTAINTY_INTERPRETATION" if not overlap_verified else "VERIFIED_WITHIN_SCOPE",
        ),
        CausalObligation(
            obligation_id="OBL-04",
            kind=ObligationKind.COMPUTATIONAL_CHECK,
            statement="Weak-instrument-robust confidence sets (Fieller / Anderson-Rubin) are computed.",
            status=ObligationStatus.SATISFIED_WITHIN_SCOPE if weak_iv_run else ObligationStatus.NOT_RUN,
            testability="COMPUTATIONALLY_VERIFIABLE",
            claim_restriction="NONE" if weak_iv_run else "WEAK_IV_UNCHECKED",
        ),
        CausalObligation(
            obligation_id="OBL-05",
            kind=ObligationKind.REFERENCE_PARITY,
            statement="Numerical parity verified against registered external reference software (Gate E).",
            status=ObligationStatus.SATISFIED_WITHIN_SCOPE if reference_validated else ObligationStatus.NOT_RUN,
            testability="EXTERNAL_REFERENCE_COMPARISON",
            nonclosing_evidence=("estimator_agreement_on_same_gwas",),
            claim_restriction="NO_REFERENCE_EQUIVALENCE_CLAIM" if not reference_validated else "SCOPED_PARITY_ONLY",
        ),
        CausalObligation(
            obligation_id="OBL-06",
            kind=ObligationKind.STATISTICAL_CALIBRATION,
            statement="Monte Carlo Type I error and coverage calibrated under registered scenarios (Gate F).",
            status=ObligationStatus.SATISFIED_WITHIN_SCOPE if calibration_passed else ObligationStatus.NOT_RUN,
            testability="REGISTERED_MONTE_CARLO_BENCHMARK",
            claim_restriction="UNCALIBRATED_FINITE_SAMPLE" if not calibration_passed else "CALIBRATED_WITHIN_DOMAIN",
        ),
        CausalObligation(
            obligation_id="OBL-07",
            kind=ObligationKind.EMPIRICAL_REPLICATION,
            statement="Independent empirical replication across non-overlapping cohorts.",
            status=ObligationStatus.SUPPORTED_WITHIN_SCOPE if independent_replications > 0 else ObligationStatus.OPEN,
            testability="INDEPENDENT_COHORT_GWAS",
            nonclosing_evidence=("multiple_estimators_same_gwas", "computational_replay"),
            claim_restriction="DISCOVERY_ONLY" if independent_replications == 0 else "REPLICATED_WITHIN_SCOPE",
        ),
    )

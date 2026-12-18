"""Extended observation states, abstention taxonomy, L7 simultaneous uncertainty, and reporting labels (EG-804, EG-805, EG-806, ALG-R4-06)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_genomics.version import BAR_INCREMENT


class ExtendedObservationState(str, Enum):
    """Fine-grained observation states preventing zero substitution (EG-804)."""

    OBSERVED = "OBSERVED"
    EMPTY_WINDOW = "EMPTY_WINDOW"
    PARTIAL_COVERAGE = "PARTIAL_COVERAGE"
    COARSE_OBSERVATION = "COARSE_OBSERVATION"
    REFERENCE_UNAVAILABLE = "REFERENCE_UNAVAILABLE"
    ALLELE_UNRESOLVED = "ALLELE_UNRESOLVED"
    INSUFFICIENT_INFORMATION = "INSUFFICIENT_INFORMATION"
    DEADLINE_EXCEEDED = "DEADLINE_EXCEEDED"
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    NOT_EVALUATED = "NOT_EVALUATED"


class FibreAbstentionReason(str, Enum):
    """Multi-label abstention taxonomy (EG-805)."""

    LD_REFERENCE_MISMATCH = "LD_REFERENCE_MISMATCH"
    ALLELIC_HETEROGENEITY = "ALLELIC_HETEROGENEITY"
    MULTIPLE_COMPATIBLE_SIGNALS = "MULTIPLE_COMPATIBLE_SIGNALS"
    MARGINAL_ONLY_INFORMATION = "MARGINAL_ONLY_INFORMATION"
    JOINT_LAW_UNIDENTIFIED = "JOINT_LAW_UNIDENTIFIED"
    INSUFFICIENT_VARIANT_COVERAGE = "INSUFFICIENT_VARIANT_COVERAGE"
    TARGET_UNIDENTIFIABLE = "TARGET_UNIDENTIFIABLE"
    NUMERICAL_INSTABILITY = "NUMERICAL_INSTABILITY"
    MATRIX_UNCERTIFIED = "MATRIX_UNCERTIFIED"
    MODEL_CLASS_UNRESOLVED = "MODEL_CLASS_UNRESOLVED"
    DEPENDENCE_UNKNOWN = "DEPENDENCE_UNKNOWN"


class FinalDecision(str, Enum):
    """L7 decision states: REFUSE means claim not permitted under criteria, not biological falsity (EG-806)."""

    SUPPORT = "SUPPORT"
    REFUSE = "REFUSE"
    ABSTAIN = "ABSTAIN"


class ReportingStatusLabel(str, Enum):
    """Reporting distinction between estimates, bounds, and withdrawals (ALG-R4-06)."""

    OBSERVED_ESTIMATE = "OBSERVED_ESTIMATE"
    ONE_SIDED_BOUND = "ONE_SIDED_BOUND"
    POTENTIAL_UNDERESTIMATION = "POTENTIAL_UNDERESTIMATION"
    WITHDRAWN_RESULT = "WITHDRAWN_RESULT"
    NOT_A_MEASUREMENT = "NOT_A_MEASUREMENT"
    NOT_EVALUATED = "NOT_EVALUATED"


@dataclass(frozen=True)
class SimultaneousUncertaintyRecord:
    """L7 simultaneous uncertainty record linked to multiplicity policy (EG-806)."""

    decision: FinalDecision
    uncertainty_type: str  # SIMULTANEOUS | MARGINAL | FDR | FWER | BAYESIAN_CREDIBLE | IDENTIFIED_SET | SENSITIVITY_REGION
    family_id: str
    family_size: int
    correction_method: str
    coverage_target: float = 0.95
    coverage_verified: bool = False
    dependence_assumptions: tuple[str, ...] = ()
    abstention_reasons: tuple[FibreAbstentionReason, ...] = ()
    reporting_label: ReportingStatusLabel = ReportingStatusLabel.OBSERVED_ESTIMATE
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must always be 0.")
        if self.family_size < 1:
            raise ValueError("family_size must be >= 1.")
        if self.uncertainty_type == "SIMULTANEOUS" and not self.coverage_verified and self.decision == FinalDecision.SUPPORT:
            raise ValueError("Unsupported simultaneous claims cannot return SUPPORT; must ABSTAIN or REFUSE (EG-806).")

    @property
    def uncertainty_status(self) -> str:
        return "VERIFIED_WITHIN_SCOPE" if self.coverage_verified else "NOT_ESTABLISHED"

    def to_dict(self) -> dict[str, Any]:
        return {
            "decision": self.decision.value,
            "uncertainty_type": self.uncertainty_type,
            "family_id": self.family_id,
            "family_size": self.family_size,
            "correction_method": self.correction_method,
            "coverage_target": self.coverage_target,
            "coverage_verified": self.coverage_verified,
            "dependence_assumptions": list(self.dependence_assumptions),
            "abstention_reasons": [r.value for r in self.abstention_reasons],
            "reporting_label": self.reporting_label.value,
            "uncertainty_status": self.uncertainty_status,
            "bar_increment": self.bar_increment,
        }

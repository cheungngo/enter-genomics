"""ATLAS-R3 BaselineAssumptionAudit separating ordinary S-LDSC from cov-LDSC (ATLAS-INV-024/025)."""
from __future__ import annotations
from dataclasses import dataclass
from enum import StrEnum


class BaselineAuditStatus(StrEnum):
    BASELINE_AVAILABLE = "BASELINE_AVAILABLE"
    BASELINE_COMPATIBILITY_UNKNOWN = "BASELINE_COMPATIBILITY_UNKNOWN"
    BASELINE_INCOMPATIBLE = "BASELINE_INCOMPATIBLE"
    BASELINE_COLLINEARITY = "BASELINE_COLLINEARITY"
    FOCAL_EFFECT_UNIDENTIFIABLE = "FOCAL_EFFECT_UNIDENTIFIABLE"
    BASELINE_DEPENDENT_RESULT = "BASELINE_DEPENDENT_RESULT"
    COVARIATE_ADJUSTMENT_NOT_ESTABLISHED = "COVARIATE_ADJUSTMENT_NOT_ESTABLISHED"
    INCONCLUSIVE = "INCONCLUSIVE"


@dataclass(frozen=True, slots=True)
class BaselineAssumptionAudit:
    baseline_model_id: str
    status: BaselineAuditStatus
    covariate_adjusted_ld_verified: bool = False
    is_cov_ldsc_equivalent: bool = False
    bar_increment: int = 0

    def __post_init__(self) -> None:
        if self.is_cov_ldsc_equivalent and not self.covariate_adjusted_ld_verified:
            raise ValueError(
                "ATLAS-INV-025 violation: cannot claim cov-LDSC equivalence without verified covariate-adjusted LD."
            )

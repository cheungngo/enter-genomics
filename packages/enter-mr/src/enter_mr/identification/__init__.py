"""Stage 2 flagship identification engine (ECIG, contrasts, observational equivalence)."""

from enter_mr.identification.contrasts import (
    ContrastIdentificationCertificate,
    ExposureEquivalenceClass,
    IdentifiableContrast,
    WeakDirectionReport,
    check_contrast_identifiability,
)
from enter_mr.identification.equivalence import (
    CompetingModel,
    ModelCompatibility,
    ObservationalEquivalenceReport,
    audit_observational_equivalence,
)
from enter_mr.identification.geometry import (
    IdentificationReport,
    NumericalRankReport,
    StatisticalStrengthReport,
    audit_design,
)

__all__ = [
    "CompetingModel",
    "ContrastIdentificationCertificate",
    "ExposureEquivalenceClass",
    "IdentifiableContrast",
    "IdentificationReport",
    "ModelCompatibility",
    "NumericalRankReport",
    "ObservationalEquivalenceReport",
    "StatisticalStrengthReport",
    "WeakDirectionReport",
    "audit_design",
    "audit_observational_equivalence",
    "check_contrast_identifiability",
]

from enter_mr.identification.certificates import (
    DrugTargetProxyContract,
    DrugTargetProxyKind,
    MRIdentificationCertificate,
    MediationCompatibilityCertificate,
    issue_mvmr_identification_certificate,
    ld_aware_anderson_rubin_test,
)

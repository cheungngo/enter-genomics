"""SHIELD-R5 Spectral-Cert matrix numerical, inertia, and spectral perturbation assessment (ADR-005 quarantined)."""

from enter_genomics.contracts.shield.matrices import (
    MatrixInertiaWitness,
    MatrixNumericalAssessment,
    MatrixNumericalError,
    MatrixTransformationWitness,
    RegularizationKind,
    SpectralTruncationAssessment,
    apply_declared_regularization,
    assess_matrix_numerics,
    assess_spectral_truncation,
)

RESEARCH_ID = "SHIELD-R5"
EXPERIMENTAL = True
PROMOTABLE = False
BAR_INCREMENT = 0

__all__ = [
    "BAR_INCREMENT",
    "EXPERIMENTAL",
    "MatrixInertiaWitness",
    "MatrixNumericalAssessment",
    "MatrixNumericalError",
    "MatrixTransformationWitness",
    "PROMOTABLE",
    "RESEARCH_ID",
    "RegularizationKind",
    "SpectralTruncationAssessment",
    "apply_declared_regularization",
    "assess_matrix_numerics",
    "assess_spectral_truncation",
]

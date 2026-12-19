"""ENTER-SPATIAL: Spatial transcriptomics coverage, null validation, and neuropathology bridge (ENTER-SIS 4.0)."""

from __future__ import annotations

from enter_spatial.coverage import (
    NeuropathologyBridgeResult,
    SpatialAbsenceReason,
    SpatialCoverageCertificate,
    audit_neuropathology_bridge,
    classify_spatial_feature_status,
)
from enter_spatial.nulls import (
    PERMUTATION_BUDGETS,
    SpatialNullKind,
    SpatialNullResult,
    layer_restricted_permutation_test,
    minimum_empirical_p,
)

__version__ = "0.1.0"
BAR_INCREMENT: int = 0

__all__ = [
    "BAR_INCREMENT",
    "NeuropathologyBridgeResult",
    "PERMUTATION_BUDGETS",
    "SpatialAbsenceReason",
    "SpatialCoverageCertificate",
    "SpatialNullKind",
    "SpatialNullResult",
    "__version__",
    "audit_neuropathology_bridge",
    "classify_spatial_feature_status",
    "layer_restricted_permutation_test",
    "minimum_empirical_p",
]

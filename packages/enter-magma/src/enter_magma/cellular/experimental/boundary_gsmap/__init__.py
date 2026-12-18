"""ATLAS-R1 Boundary-gsMap (experimental, ADR-005 quarantined, BAR_INCREMENT=0)."""
from enter_magma.cellular.experimental.boundary_gsmap.contracts import (
    BoundaryMixingReport,
    SpatialInterpretationStatus,
)
from enter_magma.cellular.experimental.boundary_gsmap.geometry import check_rigid_rotation_invariance
from enter_magma.cellular.experimental.boundary_gsmap.identity import IDENTITY, SPATIAL_METHOD_IDENTITIES
from enter_magma.cellular.experimental.boundary_gsmap.operators import compute_cross_compartment_mixing
from enter_magma.cellular.experimental.boundary_gsmap.regional_evidence import SpatialRegionEvidenceV1
from enter_magma.cellular.experimental.boundary_gsmap.registration import assess_section_registration

__all__ = [
    "BoundaryMixingReport",
    "IDENTITY",
    "SPATIAL_METHOD_IDENTITIES",
    "SpatialInterpretationStatus",
    "SpatialRegionEvidenceV1",
    "assess_section_registration",
    "check_rigid_rotation_invariance",
    "compute_cross_compartment_mixing",
]

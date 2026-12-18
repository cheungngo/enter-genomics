"""ATLAS-R1 Boundary-gsMap identity metadata (ADR-005 quarantined, non-promotable)."""
from __future__ import annotations

IDENTITY = {
    "research_program": "ATLAS-R1",
    "display_name": "Boundary-gsMap",
    "owner": "ENG-MAGMA",
    "implementation_status": "CONTRACTS_IMPLEMENTED",
    "scientific_status": "EXPERIMENTAL",
    "reference_parity": "NOT_VERIFIED",
    "empirical_validation": "NOT_RUN",
    "promotable": False,
    "bar_increment": 0,
}

SPATIAL_METHOD_IDENTITIES = (
    "ENTER_MICRODOMAIN_KNN_V1",
    "GSMAP_REFERENCE_EXTERNAL",
    "GSMAP2_REFERENCE_EXTERNAL",
    "BOUNDARY_GSMAP_EXPERIMENTAL",
)

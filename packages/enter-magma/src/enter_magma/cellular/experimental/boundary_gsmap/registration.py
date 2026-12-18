"""ATLAS-R1 cross-section registration honesty helper."""
from __future__ import annotations
from typing import Any


def assess_section_registration(
    section_ids: list[str],
    *,
    transform_documented: bool = False,
    uncertainty_available: bool = False,
) -> dict[str, Any]:
    if not transform_documented:
        status = "COORDINATES_AVAILABLE"
    elif not uncertainty_available:
        status = "REGISTRATION_DOCUMENTED"
    else:
        status = "REGISTRATION_UNCERTAINTY_AVAILABLE"
    return {
        "section_count": len(set(section_ids)),
        "status": status,
        "foliation_invariance_claimed": False,
        "bar_increment": 0,
    }

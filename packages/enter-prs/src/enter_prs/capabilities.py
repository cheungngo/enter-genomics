"""Capability discovery for ENTER-PRS (SHIELD-R3)."""

from __future__ import annotations

from typing import Any
from enter_prs.version import BAR_INCREMENT, COMPONENT_ID, EXPERIMENTAL, PROMOTABLE, __version__


def get_capabilities() -> dict[str, Any]:
    return {
        "component_id": COMPONENT_ID,
        "distribution_name": "enter-prs",
        "python_namespace": "enter_prs",
        "version": __version__,
        "research_id": "SHIELD-R3",
        "display_name": "Pullback-XPASS",
        "discoverable": True,
        "implementation_status": "CONTRACTS_IMPLEMENTED",
        "assessment_contracts_available": True,
        "executable_estimator": False,
        "reference_equivalence": "NOT_VERIFIED",
        "empirical_validation": "NOT_EVALUATED",
        "clinical_validation": "NOT_EVALUATED",
        "experimental": EXPERIMENTAL,
        "promotable": PROMOTABLE,
        "bar_increment": BAR_INCREMENT,
    }

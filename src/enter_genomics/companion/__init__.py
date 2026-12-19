"""ENTER-Genomics Scientific Companion (v1 offline renderer + v2 grounded companion)."""

from enter_genomics.companion.companion import (
    COMPANION_SECTIONS,
    build_companion_model,
    render_companion_html,
    render_resolve_report,
)
from enter_genomics.companion.companion_v2 import (
    ConnectionEdge,
    ConnectionEdgeKind,
    GroundedEvidenceRecord,
    ScientificCompanionV2,
    ScientificProblem,
    build_study_083_companion,
)

__all__ = [
    "COMPANION_SECTIONS",
    "ConnectionEdge",
    "ConnectionEdgeKind",
    "GroundedEvidenceRecord",
    "ScientificCompanionV2",
    "ScientificProblem",
    "build_companion_model",
    "build_study_083_companion",
    "render_companion_html",
    "render_resolve_report",
]

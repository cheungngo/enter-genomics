"""MR-416 & MR-421: Reference software discovery, comparison artifacts, and Gate E evaluation."""

from enter_mr.reference.comparison import (
    ReferenceComparisonArtifact,
    evaluate_reference_artifact,
    load_reference_artifact,
)

__all__ = [
    "ReferenceComparisonArtifact",
    "evaluate_reference_artifact",
    "load_reference_artifact",
]

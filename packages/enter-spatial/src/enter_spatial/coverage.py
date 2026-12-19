"""Spatial Coverage Certificates, Typed Feature Absence, and Neuropathology Bridge (Section 9.2 & 9.4)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence


class SpatialAbsenceReason(str, Enum):
    ASSAY_NOT_MEASURED = "ASSAY_NOT_MEASURED"
    FEATURE_NOT_IN_PANEL = "FEATURE_NOT_IN_PANEL"
    LAYER_NOT_ANNOTATED = "LAYER_NOT_ANNOTATED"
    CELL_EXCLUDED_BY_QC = "CELL_EXCLUDED_BY_QC"
    TRUE_ZERO_EXPRESSION = "TRUE_ZERO_EXPRESSION"
    BELOW_DETECTION_LIMIT = "BELOW_DETECTION_LIMIT"
    OBSERVED = "OBSERVED"


@dataclass(frozen=True)
class SpatialCoverageCertificate:
    platform: str
    raw_cells: int
    retained_cells: int
    n_donors: int
    n_sections: int
    retained_layers: tuple[str, ...]
    missing_layers: tuple[str, ...]
    feature_statuses: Mapping[str, str]
    bar_increment: int = 0

    @property
    def excluded_cells(self) -> int:
        return max(0, self.raw_cells - self.retained_cells)

    @property
    def retained_fraction(self) -> float:
        return float(self.retained_cells / self.raw_cells) if self.raw_cells > 0 else 0.0

    @property
    def selection_audit_required(self) -> bool:
        return self.retained_fraction < 0.50 or bool(self.missing_layers)

    def to_dict(self) -> dict[str, Any]:
        return {
            "platform": self.platform,
            "raw_cells": self.raw_cells,
            "retained_cells": self.retained_cells,
            "excluded_cells": self.excluded_cells,
            "retained_fraction": self.retained_fraction,
            "n_donors": self.n_donors,
            "n_sections": self.n_sections,
            "retained_layers": list(self.retained_layers),
            "missing_layers": list(self.missing_layers),
            "selection_audit_required": self.selection_audit_required,
            "feature_statuses": dict(self.feature_statuses),
            "bar_increment": self.bar_increment,
        }


def classify_spatial_feature_status(
    feature_name: str,
    *,
    assay_available: bool,
    panel_features: Sequence[str],
    observed_nonzero_count: int | None = None,
) -> SpatialAbsenceReason:
    """Explicitly separate FEATURE_NOT_IN_PANEL (e.g. NMNAT2 in MERFISH) from TRUE_ZERO_EXPRESSION."""
    if not assay_available:
        return SpatialAbsenceReason.ASSAY_NOT_MEASURED
    panel_upper = {f.upper() for f in panel_features}
    if feature_name.upper() not in panel_upper:
        return SpatialAbsenceReason.FEATURE_NOT_IN_PANEL
    if observed_nonzero_count is None:
        return SpatialAbsenceReason.BELOW_DETECTION_LIMIT
    if observed_nonzero_count == 0:
        return SpatialAbsenceReason.TRUE_ZERO_EXPRESSION
    return SpatialAbsenceReason.OBSERVED


def normalize_donor_id(donor_id: str) -> str:
    """Normalize SEA-AD / QNP donor IDs (strip whitespace, unify separators, uppercase)."""
    return re.sub(r"[^A-Z0-9]+", "_", donor_id.strip().upper()).strip("_")


@dataclass(frozen=True)
class NeuropathologyBridgeResult:
    n_expression_donors: int
    n_pathology_donors: int
    n_matched_donors: int
    matched_donor_ids: tuple[str, ...]
    pathology_contributed_to_cps: bool
    independent_pathology_validation: bool
    status: str
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_expression_donors": self.n_expression_donors,
            "n_pathology_donors": self.n_pathology_donors,
            "n_matched_donors": self.n_matched_donors,
            "matched_donor_ids": list(self.matched_donor_ids),
            "pathology_contributed_to_cps": self.pathology_contributed_to_cps,
            "independent_pathology_validation": self.independent_pathology_validation,
            "status": self.status,
            "bar_increment": self.bar_increment,
        }


def audit_neuropathology_bridge(
    expression_donor_ids: Sequence[str],
    pathology_donor_ids: Sequence[str],
    *,
    pathology_contributed_to_cps: bool = False,
) -> NeuropathologyBridgeResult:
    """Match donors after canonical ID normalization and audit CPS circularity."""
    expr_norm = {normalize_donor_id(d) for d in expression_donor_ids}
    path_norm = {normalize_donor_id(d) for d in pathology_donor_ids}
    matched = tuple(sorted(expr_norm.intersection(path_norm)))

    if not matched:
        status = "NO_MATCHED_DONORS"
        indep = False
    elif pathology_contributed_to_cps:
        status = "CIRCULAR_NOT_INDEPENDENT_VALIDATION"
        indep = False
    else:
        status = "MATCHED_INDEPENDENT_PATHOLOGY"
        indep = True

    return NeuropathologyBridgeResult(
        n_expression_donors=len(expr_norm),
        n_pathology_donors=len(path_norm),
        n_matched_donors=len(matched),
        matched_donor_ids=matched,
        pathology_contributed_to_cps=pathology_contributed_to_cps,
        independent_pathology_validation=indep,
        status=status,
        bar_increment=0,
    )

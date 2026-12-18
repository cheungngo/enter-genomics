"""ENTER-Cellular & ENTER-Spatial (internal experimental extensions): donor-aware inference & sparse CSR graphs (PLAN-026..027 / Section 10)."""

from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import sparse, stats

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.missingness import Lifted, MissingReason


def donor_pseudobulk_contrast(
    *,
    cell_values: Sequence[float],
    donor_ids: Sequence[str],
    group_labels: Sequence[int],
    min_donors_per_group: int = 3,
) -> dict[str, Any]:
    """Aggregate single-cell observations to donor-level pseudobulk to prevent cell-level pseudoreplication (103E-C-001)."""
    vals = np.asarray(cell_values, dtype=float)
    if len(donor_ids) != vals.size or len(group_labels) != vals.size:
        raise ScientificInvariantError("CELL-001", "cell_values, donor_ids, and group_labels must have identical length.")

    by_donor: dict[str, list[float]] = {}
    donor_group: dict[str, int] = {}
    for v, d, g in zip(vals, donor_ids, group_labels):
        if not math.isfinite(float(v)):
            continue
        ds = str(d)
        gi = int(g)
        if ds in donor_group and donor_group[ds] != gi:
            raise ScientificInvariantError("CELL-002", f"Donor {ds} has inconsistent group labels.")
        donor_group[ds] = gi
        by_donor.setdefault(ds, []).append(float(v))

    g1 = [float(np.mean(vs)) for d, vs in by_donor.items() if donor_group[d] == 1]
    g0 = [float(np.mean(vs)) for d, vs in by_donor.items() if donor_group[d] == 0]
    if len(g1) < min_donors_per_group or len(g0) < min_donors_per_group:
        return {
            "n_cells": int(vals.size),
            "n_donors_group1": len(g1),
            "n_donors_group0": len(g0),
            "effect": Lifted.missing(
                MissingReason.INSUFFICIENT_DONORS,
                source_engine="enter-genomics.extensions.cellular_spatial",
                operation_id="donor_pseudobulk_contrast",
                stage="donor_count_check",
                detail=f"Need >= {min_donors_per_group} donors/group; observed ({len(g1)}, {len(g0)}).",
            ),
        }

    t_res = stats.ttest_ind(g1, g0, equal_var=False)
    return {
        "n_cells": int(vals.size),
        "n_donors_group1": len(g1),
        "n_donors_group0": len(g0),
        "effect": Lifted.observed(float(np.mean(g1) - np.mean(g0))),
        "t_stat": float(t_res.statistic),
        "p_value": float(t_res.pvalue),
        "inference_unit": "DONOR_PSEUDOBULK",
    }


def build_sparse_spatial_graph(
    coords: np.ndarray | Sequence[Sequence[float]],
    *,
    radius: float,
) -> sparse.csr_matrix:
    """Build O(kN) sparse CSR spatial neighborhood matrix rather than dense O(N^2) adjacency (Section 10.2 & 16.2)."""
    from scipy.spatial import cKDTree

    pts = np.asarray(coords, dtype=float)
    if pts.ndim != 2 or pts.shape[0] == 0:
        raise ScientificInvariantError("SPAT-001", "coords must be a non-empty 2D array.")
    if radius <= 0.0 or not math.isfinite(radius):
        raise ScientificInvariantError("SPAT-002", f"radius must be finite and > 0; got {radius!r}.")
    tree = cKDTree(pts)
    pairs = tree.query_pairs(r=radius, output_type="ndarray")
    n = pts.shape[0]
    if pairs.size == 0:
        return sparse.csr_matrix((n, n), dtype=float)
    rows = np.concatenate([pairs[:, 0], pairs[:, 1]])
    cols = np.concatenate([pairs[:, 1], pairs[:, 0]])
    data = np.ones(rows.size, dtype=float)
    return sparse.csr_matrix((data, (rows, cols)), shape=(n, n))


def evaluate_spatial_sensitivity_gate(
    *,
    p_raw: float | None,
    p_umi_adjusted: float | None,
    p_immune_burden_adjusted: float | None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Require all three mandatory spatial sensitivities (raw, UMI-adjusted, immune-burden-adjusted) (103E-C-003).

    Missing UMI-adjusted or immune-burden-adjusted p-values can NEVER pass the gate.
    """
    sensitivities: Mapping[str, float | None] = {
        "raw": p_raw,
        "umi_adjusted": p_umi_adjusted,
        "immune_burden_adjusted": p_immune_burden_adjusted,
    }
    missing = [k for k, v in sensitivities.items() if v is None or not math.isfinite(float(v))]
    if missing:
        return {
            "status": "INCOMPLETE_REQUIRED_SENSITIVITY",
            "passed": False,
            "missing_sensitivities": missing,
            "claim_ceiling": "NON_PROMOTABLE",
        }
    failed = [k for k, v in sensitivities.items() if float(v) >= alpha]
    if failed:
        return {
            "status": "SENSITIVITY_NOT_SUPPORTED",
            "passed": False,
            "failed_sensitivities": failed,
            "claim_ceiling": "EXPLORATORY_SPATIAL_PROXIMITY",
        }
    return {
        "status": "ALL_SENSITIVITIES_SUPPORTED",
        "passed": True,
        "missing_sensitivities": [],
        "claim_ceiling": "SPATIAL_CO_LOCALIZATION_ASSOCIATION",
    }

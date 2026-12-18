"""Quarantined (ADR-005) assumption-gap and minimal convex contradiction witness extraction.

Implements:
- EG-ALG-13B (ENTER-ASSUMPTION-GAP): Exact uniform & weighted interval incompatibility radius
- EG-ALG-14B (ENTER-MINCONFLICT): Helly-bounded minimal convex contradiction witness extraction

All outputs carry ``experimental=True``, ``adr_005_quarantined=True``, and ``bar_increment=0``.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
from scipy.optimize import linprog

from enter_genomics.version import BAR_INCREMENT


# ---------------------------------------------------------------------------
# EG-ALG-13B — ENTER-ASSUMPTION-GAP
# ---------------------------------------------------------------------------

def interval_incompatibility_radius(
    intervals: Sequence[tuple[float, float]],
    scales: Sequence[float] | None = None,
    labels: Sequence[str] | None = None,
) -> dict[str, Any]:
    """EG-ALG-13B (ENTER-ASSUMPTION-GAP): Uniform and weighted interval conflict radius."""
    if not intervals:
        raise ValueError("intervals must be non-empty.")
    iv = [(float(l), float(u)) for l, u in intervals]
    for l, u in iv:
        if l > u:
            raise ValueError(f"Invalid interval [{l}, {u}]: lower > upper.")
    names = [str(x) for x in labels] if labels is not None else [f"I_{k + 1}" for k in range(len(iv))]

    l_max = max(l for l, _ in iv)
    u_min = min(u for _, u in iv)
    compatible = l_max <= u_min + 1e-12
    r_uniform = 0.5 * max(0.0, l_max - u_min)
    witness_theta = 0.5 * (l_max + u_min) if not compatible else 0.5 * (l_max + u_min)

    if scales is None:
        s_vec = [1.0] * len(iv)
    else:
        if len(scales) != len(iv):
            raise ValueError("scales must match length of intervals.")
        s_vec = [float(s) for s in scales]
        if any(s <= 0.0 for s in s_vec):
            raise ValueError("All scenario scales s_k must be > 0.")

    r_weighted = 0.0
    worst_pair: tuple[str, str] | None = None
    for i in range(len(iv)):
        for j in range(len(iv)):
            gap = iv[i][0] - iv[j][1]
            if gap > 0.0:
                val = gap / (s_vec[i] + s_vec[j])
                if val > r_weighted:
                    r_weighted = val
                    worst_pair = (names[i], names[j])

    return {
        "algorithm_id": "EG-ALG-13B",
        "algorithm_name": "ENTER-ASSUMPTION-GAP",
        "compatible": compatible,
        "common_intersection": [l_max, u_min] if compatible else None,
        "uniform_conflict_radius": r_uniform,
        "weighted_conflict_radius": r_weighted,
        "minimum_relaxation_witness": witness_theta,
        "maximizing_conflict_pair": list(worst_pair) if worst_pair is not None else None,
        "witness_note": "Minimum-relaxation witness is a geometric compatibility point, not an estimated biological effect.",
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-14B — ENTER-MINCONFLICT
# ---------------------------------------------------------------------------

def _polytope_feasible(constraints: Sequence[tuple[np.ndarray, np.ndarray]], dim: int) -> bool:
    """Check feasibility of intersection of linear inequality sets A_i x <= b_i."""
    if not constraints:
        return True
    a_ub = np.vstack([c[0] for c in constraints])
    b_ub = np.concatenate([c[1] for c in constraints])
    res = linprog(c=np.zeros(dim, dtype=float), A_ub=a_ub, b_ub=b_ub, bounds=(None, None), method="highs")
    return bool(res.success)


def extract_minimal_convex_conflict(
    named_constraints: Sequence[tuple[str, np.ndarray | Sequence[Sequence[float]], np.ndarray | Sequence[float]]],
) -> dict[str, Any]:
    """EG-ALG-14B (ENTER-MINCONFLICT): Check pairwise vs global convex feasibility & extract minimal witness (<= d+1).

    Each element is ``(name, A_i, b_i)`` representing the convex polyhedron ``{x in R^d : A_i x <= b_i}``.
    """
    if not named_constraints:
        raise ValueError("named_constraints must be non-empty.")
    parsed: list[tuple[str, np.ndarray, np.ndarray]] = []
    dim: int | None = None
    for name, a_raw, b_raw in named_constraints:
        a_m = np.atleast_2d(np.asarray(a_raw, dtype=float))
        b_v = np.asarray(b_raw, dtype=float).ravel()
        if a_m.shape[0] != b_v.shape[0]:
            raise ValueError(f"Constraint {name!r}: A rows != b length.")
        if dim is None:
            dim = a_m.shape[1]
        elif a_m.shape[1] != dim:
            raise ValueError(f"Constraint {name!r}: dimension mismatch {a_m.shape[1]} != {dim}.")
        parsed.append((str(name), a_m, b_v))

    assert dim is not None
    # Pairwise consistency check
    pairwise_ok = True
    for i in range(len(parsed)):
        for j in range(i + 1, len(parsed)):
            if not _polytope_feasible([(parsed[i][1], parsed[i][2]), (parsed[j][1], parsed[j][2])], dim):
                pairwise_ok = False
                break
        if not pairwise_ok:
            break

    global_ok = _polytope_feasible([(a, b) for _, a, b in parsed], dim)
    if global_ok:
        return {
            "algorithm_id": "EG-ALG-14B",
            "algorithm_name": "ENTER-MINCONFLICT",
            "dimension": dim,
            "helly_upper_bound": dim + 1,
            "pairwise_consistency": pairwise_ok,
            "global_consistency": True,
            "minimal_conflict_size": 0,
            "conflict_witness": [],
            "decision": "CONSISTENT_WITHIN_SCOPE",
            "experimental": True,
            "adr_005_quarantined": True,
            "bar_increment": BAR_INCREMENT,
        }

    # Deletion-filter minimal unsatisfiable subset (MUS); by Helly's theorem size <= d + 1
    active = list(range(len(parsed)))
    for idx in list(active):
        candidate = [k for k in active if k != idx]
        if not _polytope_feasible([(parsed[k][1], parsed[k][2]) for k in candidate], dim):
            active = candidate

    witness_names = [parsed[k][0] for k in active]
    return {
        "algorithm_id": "EG-ALG-14B",
        "algorithm_name": "ENTER-MINCONFLICT",
        "dimension": dim,
        "helly_upper_bound": dim + 1,
        "pairwise_consistency": pairwise_ok,
        "global_consistency": False,
        "minimal_conflict_size": len(witness_names),
        "conflict_witness": witness_names,
        "decision": "CONTRADICTORY_EVIDENCE",
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }

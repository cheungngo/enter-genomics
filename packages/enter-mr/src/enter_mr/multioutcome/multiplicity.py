"""MR-803, MR-804 & MR-428: Causal graph edge uncertainty and registered hypothesis-family multiplicity governance."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np


class EdgeStatus(str, Enum):
    DIRECTED_UNDER_MODEL = "directed_under_model"
    DIRECTION_UNRESOLVED = "direction_unresolved"
    SHARED_FACTOR_COMPATIBLE = "shared_factor_compatible"
    BIDIRECTIONAL_COMPATIBLE = "bidirectional_compatible"
    NOT_IDENTIFIED = "not_identified"


@dataclass(frozen=True)
class HypothesisFamily:
    """MR-428: Registered scientific hypothesis family frozen prior to execution.

    Sensitivity estimators do not automatically enter the primary testing family, and missing
    p-values never silently shrink the registered denominator.
    """

    family_id: str
    estimand_ids: tuple[str, ...]
    primary_methods: tuple[str, ...]
    adjustment_method: str = "holm"
    missing_test_policy: str = "preserve_registered_denominator"
    frozen_before_execution: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "family_id": self.family_id,
            "estimand_ids": list(self.estimand_ids),
            "primary_methods": list(self.primary_methods),
            "adjustment_method": self.adjustment_method,
            "missing_test_policy": self.missing_test_policy,
            "frozen_before_execution": self.frozen_before_execution,
        }


@dataclass(frozen=True)
class MultiplicityReport:
    family_id: str
    method: str
    n_hypotheses: int
    adjusted_p_values: tuple[float, ...]
    dependence_assumption: str
    hypothesis_ids: tuple[str, ...] = ()
    n_missing_tests: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "family_id": self.family_id,
            "method": self.method,
            "n_hypotheses": self.n_hypotheses,
            "hypothesis_ids": list(self.hypothesis_ids),
            "n_missing_tests": self.n_missing_tests,
            "adjusted_p_values": list(self.adjusted_p_values),
            "dependence_assumption": self.dependence_assumption,
        }


def adjust_multiplicity(
    p_values: list[float] | np.ndarray,
    *,
    family_id: str,
    method: str = "holm",
    hypothesis_ids: tuple[str, ...] = (),
    registered_family_size: int | None = None,
) -> MultiplicityReport:
    """MR-804 & MR-428: Registered hypothesis-family adjustment (Bonferroni, Holm, BH, BY)."""
    p = np.asarray(p_values, dtype=np.float64)
    if p.ndim != 1 or p.size == 0:
        raise ValueError("p_values must be a non-empty 1D array.")
    if np.any((p < 0.0) | (p > 1.0)) or not np.all(np.isfinite(p)):
        raise ValueError("All p_values must be finite and lie in [0, 1].")
    n_obs = int(p.size)
    m = max(n_obs, int(registered_family_size)) if registered_family_size is not None else n_obs
    n_missing = m - n_obs
    key = method.lower()

    if key == "bonferroni":
        adj = np.minimum(1.0, p * m)
        dep = "arbitrary_dependence_FWER"
    elif key == "holm":
        order = np.argsort(p)
        adj_sorted = np.empty(n_obs, dtype=np.float64)
        running = 0.0
        for i, idx in enumerate(order):
            val = min(1.0, p[idx] * (m - i))
            running = max(running, val)
            adj_sorted[i] = running
        adj = np.empty(n_obs, dtype=np.float64)
        adj[order] = adj_sorted
        dep = "arbitrary_dependence_FWER"
    elif key in ("bh", "benjamini_hochberg"):
        order = np.argsort(p)
        adj_sorted = np.empty(n_obs, dtype=np.float64)
        running = 1.0
        for i in range(n_obs - 1, -1, -1):
            val = min(1.0, p[order[i]] * m / (i + 1))
            running = min(running, val)
            adj_sorted[i] = running
        adj = np.empty(n_obs, dtype=np.float64)
        adj[order] = adj_sorted
        dep = "independence_or_PRDS_FDR"
    elif key in ("by", "benjamini_yekutieli"):
        c_m = float(np.sum(1.0 / np.arange(1, m + 1)))
        order = np.argsort(p)
        adj_sorted = np.empty(n_obs, dtype=np.float64)
        running = 1.0
        for i in range(n_obs - 1, -1, -1):
            val = min(1.0, p[order[i]] * m * c_m / (i + 1))
            running = min(running, val)
            adj_sorted[i] = running
        adj = np.empty(n_obs, dtype=np.float64)
        adj[order] = adj_sorted
        dep = "arbitrary_dependence_FDR"
    else:
        raise ValueError(f"Unsupported multiplicity method: {method!r}")

    return MultiplicityReport(
        family_id=family_id,
        method=key,
        n_hypotheses=int(m),
        adjusted_p_values=tuple(float(v) for v in adj),
        dependence_assumption=dep,
        hypothesis_ids=hypothesis_ids,
        n_missing_tests=n_missing,
    )

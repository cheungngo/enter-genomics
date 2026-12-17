"""MR-1101–MR-1103: Within-family, sibling-difference IV, and population-vs-family contrast reports."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np
from scipy import stats

from enter_mr.contracts.missingness import Lifted, MissingReason


class FamilyDesign(str, Enum):
    POPULATION = "population"
    WITHIN_SIBSHIP = "within_sibship"
    SIBLING_DIFFERENCE = "sibling_difference"
    FAMILY_FIXED_EFFECT = "family_fixed_effect"
    PARENT_OFFSPRING_TRIO = "parent_offspring_trio"
    TWIN = "twin"


@dataclass(frozen=True)
class SiblingIVResult:
    design: FamilyDesign
    n_unique_families: int
    n_records: int
    effect: Lifted[float]
    family_clustered_se: Lifted[float]
    within_family_f: float
    residual_bias_warnings: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "design": self.design.value,
            "n_unique_families": self.n_unique_families,
            "n_records": self.n_records,
            "effect": self.effect.to_dict(),
            "family_clustered_se": self.family_clustered_se.to_dict(),
            "within_family_f": self.within_family_f,
            "residual_bias_warnings": list(self.residual_bias_warnings),
        }


def sibling_difference_iv(
    delta_g: np.ndarray,
    delta_x: np.ndarray,
    delta_y: np.ndarray,
    family_ids: tuple[str, ...],
) -> SiblingIVResult:
    """MR-1102: Sibling-difference IV counting unique independent families (MT-064, MT-065, ENT327/ENT328)."""
    dg = np.asarray(delta_g, dtype=np.float64)
    dx = np.asarray(delta_x, dtype=np.float64)
    dy = np.asarray(delta_y, dtype=np.float64)
    if dg.ndim != 1 or dx.shape != dg.shape or dy.shape != dg.shape or len(family_ids) != dg.size:
        raise ValueError("delta_g, delta_x, delta_y, and family_ids must share identical 1D length.")

    # Deduplicate / aggregate by unique family_id so duplicating family records never inflates n_unique_families (MT-065)
    fam_buckets: dict[str, list[int]] = {}
    for idx, fid in enumerate(family_ids):
        fam_buckets.setdefault(fid, []).append(idx)

    n_fam = len(fam_buckets)
    warnings = (
        "Within-family design reduces population stratification and dynastic bias, "
        "but does NOT eliminate horizontal pleiotropy, sibling spillover, or family selection (ENT327).",
    )
    if n_fam < 3:
        return SiblingIVResult(
            design=FamilyDesign.SIBLING_DIFFERENCE,
            n_unique_families=n_fam,
            n_records=int(dg.size),
            effect=Lifted.missing(MissingReason.UNAVAILABLE_FAMILY_STRUCTURE, "Fewer than 3 unique families"),
            family_clustered_se=Lifted.missing(MissingReason.UNAVAILABLE_FAMILY_STRUCTURE, "Fewer than 3 unique families"),
            within_family_f=0.0,
            residual_bias_warnings=warnings,
        )

    # Family-level averaged contrasts
    fg = np.array([float(np.mean(dg[idxs])) for idxs in fam_buckets.values()], dtype=np.float64)
    fx = np.array([float(np.mean(dx[idxs])) for idxs in fam_buckets.values()], dtype=np.float64)
    fy = np.array([float(np.mean(dy[idxs])) for idxs in fam_buckets.values()], dtype=np.float64)

    ss_g = float(np.sum(fg * fg))
    gx = float(np.sum(fg * fx))
    if ss_g <= 1e-12 or abs(gx) <= 1e-12:
        return SiblingIVResult(
            design=FamilyDesign.SIBLING_DIFFERENCE,
            n_unique_families=n_fam,
            n_records=int(dg.size),
            effect=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "No within-family genetic exposure variation"),
            family_clustered_se=Lifted.missing(MissingReason.ZERO_EXPOSURE_ASSOCIATION, "No within-family genetic exposure variation"),
            within_family_f=0.0,
            residual_bias_warnings=warnings,
        )

    # First-stage within-family F
    pi_hat = gx / ss_g
    rx = fx - pi_hat * fg
    s2_x = float(np.sum(rx * rx) / max(1, n_fam - 1))
    f_within = (pi_hat ** 2) * ss_g / max(s2_x, 1e-18)

    # 2SLS / Wald ratio on family-level differences
    theta = float(np.sum(fg * fy) / gx)
    resid = fy - theta * fx
    # Sandwich / family-clustered variance
    meat = float(np.sum((fg * resid) ** 2))
    var_theta = (n_fam / max(1, n_fam - 1)) * meat / (gx * gx)
    se_theta = math.sqrt(max(var_theta, 1e-18))

    return SiblingIVResult(
        design=FamilyDesign.SIBLING_DIFFERENCE,
        n_unique_families=n_fam,
        n_records=int(dg.size),
        effect=Lifted.observed(theta),
        family_clustered_se=Lifted.observed(se_theta),
        within_family_f=float(f_within),
        residual_bias_warnings=warnings,
    )


@dataclass(frozen=True)
class FamilyContrastReport:
    delta_family: float
    se_delta: float
    p_value: float
    interpretation_state: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "delta_family": self.delta_family,
            "se_delta": self.se_delta,
            "p_value": self.p_value,
            "interpretation_state": self.interpretation_state,
        }


def compare_population_vs_within_family(
    pop_effect: float,
    pop_se: float,
    within_effect: float,
    within_se: float,
    *,
    covariance: float = 0.0,
) -> FamilyContrastReport:
    """MR-1103: Compare population vs within-family estimates without conflating attenuation with proof of dynastic bias."""
    delta = pop_effect - within_effect
    var_d = pop_se ** 2 + within_se ** 2 - 2.0 * covariance
    se_d = math.sqrt(max(var_d, 1e-18))
    p_val = float(2.0 * stats.norm.sf(abs(delta / se_d)))
    if within_se > 3.0 * pop_se and p_val >= 0.05:
        state = "INSUFFICIENT_WITHIN_FAMILY_POWER"
    elif p_val >= 0.05:
        state = "DESIGN_CONCORDANT"
    elif pop_effect > within_effect:
        state = "POPULATION_ESTIMATE_LARGER"
    else:
        state = "WITHIN_FAMILY_ESTIMATE_LARGER"
    return FamilyContrastReport(delta_family=delta, se_delta=se_d, p_value=p_val, interpretation_state=state)

"""Centralized statistical kernels & genetic identification certificates (Section 7 / PLAN-012, 017-020).

Provides:
- Numerically stable ACAT (distinguishing analytical vs discrete permutation p-values, no silent 0.998 clamp)
- True covariance-aware Correlated Stouffer Z = w^T z / sqrt(w^T Sigma w)
- Distinct partial-correlation identities (PARTIAL_SPEARMAN_RANK_RESIDUAL vs SPEARMAN_OF_LINEAR_RESIDUALS vs PARTIAL_PEARSON)
- MR InstrumentSelectionPolicy / InstrumentStrengthReport (single-SNP Wald != IVW; distance pruning exploratory only)
- Colocalization DenseLocusCertificate (rejects p-value-filtered QTL subsets as dense loci)
- MethodIdentityKind separating regional mean chi-square from stratified LDSC
- MagmaBinaryDescriptor for governed external MAGMA execution
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

import numpy as np
from scipy import stats

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.missingness import Lifted, MissingReason


def acat_combine(
    p_values: Sequence[float | None],
    *,
    weights: Sequence[float] | None = None,
    p_source: str = "analytical",
) -> dict[str, Any]:
    """Numerically stable Cauchy combination (ACAT) without silent 0.998 upper clamping.

    Distinguishes analytical vs discrete permutation p-values, numerical underflow,
    and missing/invalid inputs (failing closed with Lifted.missing).
    """
    valid_p: list[float] = []
    valid_w: list[float] = []
    n_missing = 0
    raw_w = list(weights) if weights is not None else [1.0] * len(p_values)
    if len(raw_w) != len(p_values):
        raise ScientificInvariantError("STAT-001", "ACAT weights length must match p_values length.")

    for p, w in zip(p_values, raw_w):
        if p is None or not isinstance(p, (int, float)) or isinstance(p, bool) or not math.isfinite(float(p)):
            n_missing += 1
            continue
        pf = float(p)
        if pf < 0.0 or pf > 1.0:
            raise ScientificInvariantError("STAT-002", f"ACAT received invalid p-value {pf!r} outside [0, 1].")
        if w <= 0.0 or not math.isfinite(float(w)):
            raise ScientificInvariantError("STAT-003", f"ACAT weights must be finite and > 0; got {w!r}.")
        valid_p.append(pf)
        valid_w.append(float(w))

    if not valid_p:
        return {
            "p_value": Lifted.missing(
                MissingReason.INSUFFICIENT_INFORMATION,
                source_engine="enter-genomics.diagnostics",
                operation_id="acat_combine",
                stage="input_validation",
                detail="No finite p-values provided to ACAT.",
            ),
            "p_source": p_source,
            "n_valid": 0,
            "n_missing": n_missing,
        }

    if any(p == 0.0 for p in valid_p):
        return {
            "p_value": Lifted.observed(0.0),
            "p_source": p_source,
            "n_valid": len(valid_p),
            "n_missing": n_missing,
            "underflow_exact_zero": True,
        }

    w_arr = np.asarray(valid_w, dtype=float)
    w_arr = w_arr / np.sum(w_arr)
    t_stat = 0.0
    for pf, wf in zip(valid_p, w_arr):
        if pf < 1e-15:
            t_stat += wf / (pf * math.pi)
        elif pf >= 1.0 - 1e-15:
            # Handle exact p=1.0 without corrupting finite signals (discrete permutation boundary)
            if p_source == "discrete_permutation":
                t_stat += wf * math.tan((0.5 - (1.0 - 1e-12)) * math.pi)
            else:
                t_stat += wf * math.tan((0.5 - (1.0 - 1e-15)) * math.pi)
        else:
            t_stat += wf * math.tan((0.5 - pf) * math.pi)

    if t_stat > 1e15:
        p_comb = 1.0 / (t_stat * math.pi)
    else:
        p_comb = 0.5 - math.atan(t_stat) / math.pi
    p_comb = min(1.0, max(0.0, float(p_comb)))
    return {
        "p_value": Lifted.observed(p_comb),
        "p_source": p_source,
        "n_valid": len(valid_p),
        "n_missing": n_missing,
        "t_stat": float(t_stat),
    }


def correlated_stouffer_z(
    z_scores: Sequence[float],
    *,
    weights: Sequence[float] | None = None,
    cov_matrix: np.ndarray | Sequence[Sequence[float]] | None = None,
    require_covariance: bool = False,
) -> dict[str, Any]:
    """Correlation-aware Stouffer combination Z = (w^T z) / sqrt(w^T Sigma w).

    If ``cov_matrix`` is omitted:
    - When ``require_covariance=True``, returns Lifted.missing(INVALID_COVARIANCE).
    - Otherwise explicitly labels the estimate ``INDEPENDENCE_ASSUMING``.
    """
    z = np.asarray(z_scores, dtype=float)
    if z.ndim != 1 or z.size == 0 or not np.all(np.isfinite(z)):
        return {
            "z_combined": Lifted.missing(
                MissingReason.INSUFFICIENT_INFORMATION,
                source_engine="enter-genomics.diagnostics",
                operation_id="correlated_stouffer_z",
                stage="input_validation",
                detail="z_scores must be a non-empty 1D finite vector.",
            ),
            "covariance_mode": "INVALID_INPUT",
        }
    w = np.ones_like(z) if weights is None else np.asarray(weights, dtype=float)
    if w.shape != z.shape or not np.all(np.isfinite(w)) or np.all(w == 0):
        raise ScientificInvariantError("STAT-010", "Stouffer weights must match z_scores and be finite/nonzero.")

    if cov_matrix is None:
        if require_covariance:
            return {
                "z_combined": Lifted.missing(
                    MissingReason.INVALID_COVARIANCE,
                    source_engine="enter-genomics.diagnostics",
                    operation_id="correlated_stouffer_z",
                    stage="covariance_check",
                    detail="Covariance matrix Sigma is required for dependent Stouffer synthesis.",
                ),
                "covariance_mode": "UNAVAILABLE_FOR_DEPENDENT_SYNTHESIS",
            }
        denom = float(np.sqrt(np.sum(w * w)))
        z_comb = float(np.dot(w, z) / denom)
        return {
            "z_combined": Lifted.observed(z_comb),
            "p_two_sided": float(2.0 * stats.norm.sf(abs(z_comb))),
            "covariance_mode": "INDEPENDENCE_ASSUMING",
        }

    sigma = np.asarray(cov_matrix, dtype=float)
    if sigma.shape != (z.size, z.size) or not np.all(np.isfinite(sigma)):
        return {
            "z_combined": Lifted.missing(
                MissingReason.INVALID_COVARIANCE,
                source_engine="enter-genomics.diagnostics",
                operation_id="correlated_stouffer_z",
                stage="covariance_check",
                detail="Covariance matrix must be finite and (k, k).",
            ),
            "covariance_mode": "INVALID_COVARIANCE",
        }
    var = float(w @ sigma @ w)
    if var <= 0.0:
        return {
            "z_combined": Lifted.missing(
                MissingReason.ZERO_DENOMINATOR,
                source_engine="enter-genomics.diagnostics",
                operation_id="correlated_stouffer_z",
                stage="variance_check",
                detail=f"w^T Sigma w must be > 0; got {var}.",
            ),
            "covariance_mode": "NON_POSITIVE_VARIANCE",
        }
    z_comb = float((w @ z) / math.sqrt(var))
    return {
        "z_combined": Lifted.observed(z_comb),
        "p_two_sided": float(2.0 * stats.norm.sf(abs(z_comb))),
        "covariance_mode": "COVARIANCE_AWARE",
        "variance": var,
    }


class PartialCorrelationMethod(str, Enum):
    PARTIAL_SPEARMAN_RANK_RESIDUAL = "PARTIAL_SPEARMAN_RANK_RESIDUAL"
    SPEARMAN_OF_LINEAR_RESIDUALS = "SPEARMAN_OF_LINEAR_RESIDUALS"
    PARTIAL_PEARSON = "PARTIAL_PEARSON"


def partial_correlation(
    x: Sequence[float],
    y: Sequence[float],
    covariates: np.ndarray | Sequence[Sequence[float]],
    *,
    method: PartialCorrelationMethod = PartialCorrelationMethod.PARTIAL_SPEARMAN_RANK_RESIDUAL,
) -> dict[str, Any]:
    """Compute partial correlation with explicit registered estimator identity and covariate-adjusted df."""
    xv = np.asarray(x, dtype=float)
    yv = np.asarray(y, dtype=float)
    cov = np.asarray(covariates, dtype=float)
    if cov.ndim == 1:
        cov = cov[:, None]
    n = xv.size
    if yv.size != n or cov.shape[0] != n:
        raise ScientificInvariantError("STAT-020", "x, y, and covariates must have equal sample size.")
    mask = np.isfinite(xv) & np.isfinite(yv) & np.all(np.isfinite(cov), axis=1)
    xv, yv, cov = xv[mask], yv[mask], cov[mask]
    n_eff = int(xv.size)
    p_cov = int(cov.shape[1])
    df = n_eff - p_cov - 2
    if df <= 0:
        return {
            "method": method.value,
            "r": Lifted.missing(
                MissingReason.INSUFFICIENT_INFORMATION,
                source_engine="enter-genomics.diagnostics",
                operation_id="partial_correlation",
                stage="df_check",
                detail=f"Covariate-adjusted df={df} <= 0 (n={n_eff}, p_cov={p_cov}).",
            ),
            "df": df,
        }

    design = np.column_stack([np.ones(n_eff), cov])
    if method is PartialCorrelationMethod.PARTIAL_SPEARMAN_RANK_RESIDUAL:
        xr = stats.rankdata(xv)
        yr = stats.rankdata(yv)
        design_r = np.column_stack([np.ones(n_eff), np.apply_along_axis(stats.rankdata, 0, cov)])
        rx = xr - design_r @ np.linalg.lstsq(design_r, xr, rcond=None)[0]
        ry = yr - design_r @ np.linalg.lstsq(design_r, yr, rcond=None)[0]
        r_val = float(np.corrcoef(rx, ry)[0, 1])
    elif method is PartialCorrelationMethod.SPEARMAN_OF_LINEAR_RESIDUALS:
        rx = xv - design @ np.linalg.lstsq(design, xv, rcond=None)[0]
        ry = yv - design @ np.linalg.lstsq(design, yv, rcond=None)[0]
        r_val = float(stats.spearmanr(rx, ry).statistic)
    else:
        rx = xv - design @ np.linalg.lstsq(design, xv, rcond=None)[0]
        ry = yv - design @ np.linalg.lstsq(design, yv, rcond=None)[0]
        r_val = float(np.corrcoef(rx, ry)[0, 1])

    r_clamped = max(-0.9999999999, min(0.9999999999, r_val))
    t_stat = r_clamped * math.sqrt(df / max(1e-15, 1.0 - r_clamped * r_clamped))
    p_val = float(2.0 * stats.t.sf(abs(t_stat), df=df))
    return {
        "method": method.value,
        "r": Lifted.observed(r_val),
        "p_value": p_val,
        "df": df,
        "n_complete": n_eff,
    }


class InstrumentSelectionMode(str, Enum):
    SINGLE_STRONG_CIS_WALD = "SINGLE_STRONG_CIS_WALD"
    LD_INDEPENDENT_IVW = "LD_INDEPENDENT_IVW"
    CORRELATED_GENERALIZED_IVW = "CORRELATED_GENERALIZED_IVW"
    DISTANCE_PRUNED_EXPLORATORY_ONLY = "DISTANCE_PRUNED_EXPLORATORY_ONLY"
    WEAK_IV_ABSTAIN = "WEAK_IV_ABSTAIN"


@dataclass(frozen=True)
class InstrumentSelectionPolicy:
    """Explicit MR instrument selection policy preventing distance-pruned independence claims (PLAN-017)."""

    mode: InstrumentSelectionMode
    min_f_statistic: float = 10.0
    max_ld_r2: float | None = 0.01
    ld_reference_id: str | None = None
    allow_confirmatory_ivw: bool = True

    def __post_init__(self) -> None:
        if self.mode is InstrumentSelectionMode.LD_INDEPENDENT_IVW and not (self.ld_reference_id and self.ld_reference_id.strip()):
            raise ScientificInvariantError(
                "PLAN-017",
                "LD_INDEPENDENT_IVW requires a verified ld_reference_id; physical distance pruning is exploratory only.",
            )
        if self.mode is InstrumentSelectionMode.DISTANCE_PRUNED_EXPLORATORY_ONLY and self.allow_confirmatory_ivw:
            raise ScientificInvariantError(
                "PLAN-017",
                "DISTANCE_PRUNED_EXPLORATORY_ONLY cannot set allow_confirmatory_ivw=True.",
            )


@dataclass(frozen=True)
class InstrumentStrengthReport:
    """Per-instrument F-statistic report preventing mean-F masking and Wald-as-IVW mislabeling."""

    instrument_ids: tuple[str, ...]
    per_instrument_f: tuple[float, ...]
    estimator_label: str
    mode: InstrumentSelectionMode

    def __post_init__(self) -> None:
        if len(self.instrument_ids) != len(self.per_instrument_f) or not self.instrument_ids:
            raise ScientificInvariantError("MR-001", "InstrumentStrengthReport requires non-empty aligned IDs and F-stats.")
        if len(self.instrument_ids) == 1 and self.estimator_label.upper() == "IVW":
            raise ScientificInvariantError(
                "MR-002",
                "Single-instrument MR must be labeled Wald ratio, never IVW (Section 7.2).",
            )

    @property
    def min_f(self) -> float:
        return min(self.per_instrument_f)

    @property
    def mean_f(self) -> float:
        return sum(self.per_instrument_f) / len(self.per_instrument_f)

    @property
    def has_weak_instrument(self) -> bool:
        return self.min_f < 10.0


@dataclass(frozen=True)
class DenseLocusCertificate:
    """Colocalization dense-locus certificate rejecting p-value-filtered QTL subsets (PLAN-018 / Section 7.3)."""

    locus_id: str
    genome_build: str
    n_variants_exposure: int
    n_variants_outcome: int
    n_variants_overlap: int
    n_variants_harmonized: int
    association_statistic_source: str
    selection_filter: str
    lead_variant_covered: bool
    prior_p1: float = 1e-4
    prior_p2: float = 1e-4
    prior_p12: float = 1e-5

    @property
    def overlap_fraction(self) -> float:
        denom = max(1, min(self.n_variants_exposure, self.n_variants_outcome))
        return self.n_variants_harmonized / denom

    @property
    def eligible_for_coloc(self) -> bool:
        sf = self.selection_filter.lower().strip()
        if "p_value" in sf or "pvalue" in sf or "significant_only" in sf or "filtered" in sf:
            return False
        return self.n_variants_harmonized >= 10 and self.lead_variant_covered


class MethodIdentityKind(str, Enum):
    """Explicit separation between regional chi-square summaries, MAGMA, and stratified LDSC (PLAN-019)."""

    GENE_WINDOW_MEAN_CHI2 = "GENE_WINDOW_MEAN_CHI2"
    BINNED_MEAN_CHI2 = "BINNED_MEAN_CHI2"
    SNP_LENGTH_MATCHED_NULL = "SNP_LENGTH_MATCHED_NULL"
    MAGMA_GENE_ANALYSIS = "MAGMA_GENE_ANALYSIS"
    MAGMA_COMPETITIVE_ANALYSIS = "MAGMA_COMPETITIVE_ANALYSIS"
    STRATIFIED_LDSC = "STRATIFIED_LDSC"


@dataclass(frozen=True)
class MagmaBinaryDescriptor:
    """Governed external MAGMA binary execution descriptor (PLAN-020 / Section 7.4)."""

    executable_path: str
    version: str
    binary_sha256: str
    genome_build: str
    annotation_file: str
    reference_genotype_prefix: str
    exit_code: int
    output_verified: bool

    @property
    def valid(self) -> bool:
        return (
            bool(self.version.strip())
            and len(self.binary_sha256.strip()) == 64
            and self.exit_code == 0
            and self.output_verified
        )

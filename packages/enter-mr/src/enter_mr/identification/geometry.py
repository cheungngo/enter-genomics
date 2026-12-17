"""MR-301, MR-432 & MR-433 (ECIG): Identification geometry, Causal Identification Certificates, and contrast identifiability."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from enter_mr.contracts.estimand import EstimandContract
from enter_mr.contracts.identification import IdentificationStatus
from enter_mr.ingest.covariance import JointAssociationCovariance
from enter_mr.instruments.strength import compute_conditional_mvmr_f, compute_instrument_strength
from enter_mr.numerical.linalg import svd_rank_diagnostics


@dataclass(frozen=True)
class NumericalRankReport:
    n_instruments: int
    n_exposures: int
    numerical_rank: int
    effective_rank: float
    smallest_singular_value: float
    largest_singular_value: float
    condition_number: float
    weak_directions: tuple[tuple[float, ...], ...]
    exposure_aliases: tuple[tuple[str, str], ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "n_instruments": self.n_instruments,
            "n_exposures": self.n_exposures,
            "numerical_rank": self.numerical_rank,
            "effective_rank": self.effective_rank,
            "smallest_singular_value": self.smallest_singular_value,
            "largest_singular_value": self.largest_singular_value,
            "condition_number": self.condition_number,
            "weak_directions": [list(v) for v in self.weak_directions],
            "exposure_aliases": [list(p) for p in self.exposure_aliases],
        }


@dataclass(frozen=True)
class StatisticalStrengthReport:
    marginal_mean_f: dict[str, float]
    conditional_f: dict[str, float]
    weak_exposures: tuple[str, ...]
    adequately_supported_directions: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "marginal_mean_f": self.marginal_mean_f,
            "conditional_f": self.conditional_f,
            "weak_exposures": list(self.weak_exposures),
            "adequately_supported_directions": self.adequately_supported_directions,
        }


@dataclass(frozen=True)
class ContrastIdentifiabilityResult:
    """MR-433: Algebraic estimability check for a target linear contrast psi = c^T theta."""

    coefficients: tuple[float, ...]
    status: str
    nullspace_projection_norm: float
    numerical_rank: int
    parameter_dimension: int

    @property
    def is_estimable(self) -> bool:
        return self.status == "ALGEBRAICALLY_ESTIMABLE"

    def to_dict(self) -> dict[str, Any]:
        return {
            "coefficients": list(self.coefficients),
            "status": self.status,
            "nullspace_projection_norm": self.nullspace_projection_norm,
            "numerical_rank": self.numerical_rank,
            "parameter_dimension": self.parameter_dimension,
        }


@dataclass(frozen=True)
class CausalIdentificationCertificate:
    """MR-432: Five-question Causal Identification Certificate separating estimand, rank, strength, assumptions, and equivalence."""

    estimand_id: str
    design_rank: int
    estimand_dimension: int
    condition_number: float
    identifiable_contrasts: tuple[dict[str, Any], ...]
    unidentified_directions: tuple[tuple[float, ...], ...]
    conditional_strength: dict[str, float]
    covariance_model: dict[str, Any]
    identification_status: str
    unresolved_assumptions: tuple[str, ...]
    claim_ceiling: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "causal_identification_certificate_v2",
            "estimand_id": self.estimand_id,
            "design_rank": self.design_rank,
            "estimand_dimension": self.estimand_dimension,
            "condition_number": self.condition_number,
            "identifiable_contrasts": list(self.identifiable_contrasts),
            "unidentified_directions": [list(v) for v in self.unidentified_directions],
            "conditional_strength": self.conditional_strength,
            "covariance_model": self.covariance_model,
            "identification_status": self.identification_status,
            "unresolved_assumptions": list(self.unresolved_assumptions),
            "claim_ceiling": self.claim_ceiling,
        }


@dataclass(frozen=True)
class IdentificationReport:
    status: IdentificationStatus
    rank_report: NumericalRankReport
    strength_report: StatisticalStrengthReport
    estimable_contrasts: tuple[tuple[float, ...], ...]
    unresolved_assumptions: tuple[str, ...]
    notes: tuple[str, ...] = ()
    certificate: CausalIdentificationCertificate | None = None

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "status": self.status.value,
            "rank_report": self.rank_report.to_dict(),
            "strength_report": self.strength_report.to_dict(),
            "estimable_contrasts": [list(c) for c in self.estimable_contrasts],
            "unresolved_assumptions": list(self.unresolved_assumptions),
            "notes": list(self.notes),
        }
        if self.certificate is not None:
            out["certificate"] = self.certificate.to_dict()
        return out


def check_contrast_identifiability(
    associations: np.ndarray,
    contrast: np.ndarray | list[float] | tuple[float, ...],
    *,
    tol: float = 1e-8,
) -> ContrastIdentifiabilityResult:
    """MR-433: Test whether c lies in row(G) (equivalently c^T v = 0 for all v in ker(G))."""
    G = np.asarray(associations, dtype=np.float64)
    if G.ndim == 1:
        G = G[:, None]
    c = np.asarray(contrast, dtype=np.float64).ravel()
    if G.ndim != 2 or c.size != G.shape[1]:
        raise ValueError("Contrast length must match number of exposure columns in G.")
    c_norm = float(np.linalg.norm(c))
    if c_norm == 0.0:
        raise ValueError("Contrast vector must be nonzero.")

    svd = svd_rank_diagnostics(G)
    rank = int(svd["numerical_rank"])
    vt = svd["vt"]
    k = G.shape[1]

    if rank == k:
        proj_norm = 0.0
    else:
        null_basis = vt[rank:, :]
        proj_norm = float(np.linalg.norm(null_basis @ c) / c_norm)

    status = "ALGEBRAICALLY_ESTIMABLE" if proj_norm <= tol else "NOT_IDENTIFIED"
    return ContrastIdentifiabilityResult(
        coefficients=tuple(float(x) for x in c),
        status=status,
        nullspace_projection_norm=proj_norm,
        numerical_rank=rank,
        parameter_dimension=k,
    )


def audit_design(
    associations: np.ndarray,
    se_associations: np.ndarray,
    *,
    se_outcome: np.ndarray | None = None,
    covariance: JointAssociationCovariance | None = None,
    estimand: EstimandContract | None = None,
    exposure_names: tuple[str, ...] | None = None,
    min_conditional_f: float = 10.0,
    alias_corr_threshold: float = 0.995,
) -> IdentificationReport:
    """Flagship identification-first audit (MR-301, MR-432, MR-433).

    Separates numerical rank from statistical identification strength and emits a CausalIdentificationCertificate.
    """
    G = np.asarray(associations, dtype=np.float64)
    se_G = np.asarray(se_associations, dtype=np.float64)
    if G.ndim == 1:
        G = G[:, None]
        se_G = se_G[:, None]
    if G.ndim != 2 or se_G.shape != G.shape:
        raise ValueError("associations and se_associations must match in shape (p,) or (p, K).")

    p, k = G.shape
    names = exposure_names if exposure_names is not None else tuple(f"exposure_{i}" for i in range(k))
    est_id = f"{estimand.exposure_id}->{estimand.outcome_id}" if estimand is not None else "undeclared"
    cov_dict = covariance.to_dict() if covariance is not None else {"origin": "undeclared"}

    if p == 0:
        empty_rank = NumericalRankReport(0, k, 0, 0.0, 0.0, 0.0, float("inf"), (), ())
        empty_str = StatisticalStrengthReport({}, {}, names, 0)
        cert = CausalIdentificationCertificate(
            estimand_id=est_id,
            design_rank=0,
            estimand_dimension=k,
            condition_number=float("inf"),
            identifiable_contrasts=(),
            unidentified_directions=(),
            conditional_strength={},
            covariance_model=cov_dict,
            identification_status=IdentificationStatus.INSUFFICIENT_INFORMATION.value,
            unresolved_assumptions=("no_eligible_instruments",),
            claim_ceiling="NOT_IDENTIFIED",
        )
        return IdentificationReport(
            status=IdentificationStatus.INSUFFICIENT_INFORMATION,
            rank_report=empty_rank,
            strength_report=empty_str,
            estimable_contrasts=(),
            unresolved_assumptions=("no_eligible_instruments",),
            notes=("Zero instruments supplied.",),
            certificate=cert,
        )

    if se_outcome is not None:
        w = 1.0 / np.maximum(np.asarray(se_outcome, dtype=np.float64) ** 2, 1e-18)
    elif covariance is not None:
        w = 1.0 / np.maximum(np.diag(covariance.sigma_y), 1e-18)
    else:
        w = np.ones(p, dtype=np.float64)

    G_tilde = G * np.sqrt(w)[:, None]
    svd = svd_rank_diagnostics(G_tilde)
    s = svd["singular_values"]
    vt = svd["vt"]
    num_rank = svd["numerical_rank"]

    weak_dirs: list[tuple[float, ...]] = []
    estimable: list[tuple[float, ...]] = []
    max_s = svd["largest_singular_value"]
    for idx_s, val in enumerate(s):
        vec = tuple(float(x) for x in vt[idx_s])
        if idx_s >= num_rank or (max_s > 0 and val / max_s < 1e-3):
            weak_dirs.append(vec)
        else:
            estimable.append(vec)

    aliases: list[tuple[str, str]] = []
    for i in range(k):
        for j in range(i + 1, k):
            n_i = np.linalg.norm(G[:, i])
            n_j = np.linalg.norm(G[:, j])
            if n_i > 0 and n_j > 0:
                cos_sim = abs(float(np.dot(G[:, i], G[:, j]) / (n_i * n_j)))
                if cos_sim >= alias_corr_threshold:
                    aliases.append((names[i], names[j]))

    rank_report = NumericalRankReport(
        n_instruments=p,
        n_exposures=k,
        numerical_rank=num_rank,
        effective_rank=svd["effective_rank"],
        smallest_singular_value=svd["smallest_singular_value"],
        largest_singular_value=max_s,
        condition_number=svd["condition_number"],
        weak_directions=tuple(weak_dirs),
        exposure_aliases=tuple(aliases),
    )

    marginal_f: dict[str, float] = {}
    for j in range(k):
        rep = compute_instrument_strength(G[:, j], se_G[:, j])
        marginal_f[names[j]] = rep.mean_f

    cond_f = compute_conditional_mvmr_f(G, se_G, exposure_names=names)
    weak_exposures = tuple(name for name, fv in cond_f.items() if fv < min_conditional_f)
    strong_dirs = sum(1 for fv in cond_f.values() if fv >= min_conditional_f)

    strength_report = StatisticalStrengthReport(
        marginal_mean_f=marginal_f,
        conditional_f=cond_f,
        weak_exposures=weak_exposures,
        adequately_supported_directions=strong_dirs,
    )

    notes: list[str] = []
    if p < k or num_rank < k:
        status = IdentificationStatus.NOT_IDENTIFIED
        claim_ceiling = "NOT_IDENTIFIED"
        notes.append(
            f"Design matrix is rank-deficient (numerical_rank={num_rank} < n_exposures={k}); "
            "individual exposure effects are not separately identified."
        )
    elif len(weak_exposures) > 0:
        status = IdentificationStatus.WEAKLY_IDENTIFIED
        claim_ceiling = "WEAKLY_IDENTIFIED_SET_ONLY"
        notes.append(
            f"Conditional instrument strength below {min_conditional_f} for: {', '.join(weak_exposures)}."
        )
    else:
        status = IdentificationStatus.IDENTIFIED_UNDER_ASSUMPTIONS
        claim_ceiling = "MODEL_CONDITIONAL_CAUSAL_COMPATIBLE"
        notes.append("Full numerical rank and adequate conditional strength under declared linear model.")

    unresolved = [
        "exclusion_restriction (untestable directly)",
        "independence_from_confounding (population GWAS)",
    ]
    if covariance is not None and not covariance.to_dict().get("verified_independence", False):
        unresolved.append(f"sample_overlap_covariance ({covariance.origin.value})")
    if estimand is None:
        unresolved.append("estimand_not_declared")

    contrast_records = tuple(
        {"coefficients": list(c), "status": "ALGEBRAICALLY_ESTIMABLE"} for c in estimable
    )
    cert = CausalIdentificationCertificate(
        estimand_id=est_id,
        design_rank=num_rank,
        estimand_dimension=k,
        condition_number=svd["condition_number"],
        identifiable_contrasts=contrast_records,
        unidentified_directions=tuple(weak_dirs),
        conditional_strength=cond_f,
        covariance_model=cov_dict,
        identification_status=status.value,
        unresolved_assumptions=tuple(unresolved),
        claim_ceiling=claim_ceiling,
    )

    return IdentificationReport(
        status=status,
        rank_report=rank_report,
        strength_report=strength_report,
        estimable_contrasts=tuple(estimable),
        unresolved_assumptions=tuple(unresolved),
        notes=tuple(notes),
        certificate=cert,
    )

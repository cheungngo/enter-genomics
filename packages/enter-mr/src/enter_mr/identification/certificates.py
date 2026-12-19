"""MR Identification Certificates, Drug-Target Proxy Ontology, LD-Aware AR & Mediation Contracts (ENTER-SIS 4.0 / Section 7)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import stats


class DrugTargetProxyKind(str, Enum):
    MOLECULAR_EXPRESSION_PROXY = "MOLECULAR_EXPRESSION_PROXY"
    CODING_VARIANT_PROXY = "CODING_VARIANT_PROXY"
    BIOMARKER_CALIBRATED_CIS_PROXY = "BIOMARKER_CALIBRATED_CIS_PROXY"
    PATHWAY_ACTIVITY_PROXY = "PATHWAY_ACTIVITY_PROXY"
    PHARMACOLOGICAL_EXPOSURE = "PHARMACOLOGICAL_EXPOSURE"
    CLINICAL_INTERVENTION = "CLINICAL_INTERVENTION"


@dataclass(frozen=True)
class DrugTargetProxyContract:
    proxy_name: str
    proxy_kind: DrugTargetProxyKind
    measured_quantity: str
    gene_or_target: str
    window_kb: int | None
    clinical_equivalence_established: bool = False
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "proxy_name": self.proxy_name,
            "proxy_kind": self.proxy_kind.value,
            "measured_quantity": self.measured_quantity,
            "gene_or_target": self.gene_or_target,
            "window_kb": self.window_kb,
            "clinical_equivalence_established": self.clinical_equivalence_established,
            "bar_increment": self.bar_increment,
        }


@dataclass(frozen=True)
class MRIdentificationCertificate:
    """First-class identification output treating underidentification as a scientific result."""

    exposure_label: str
    conditional_f_by_exposure: Mapping[str, float]
    conditional_f_threshold: float
    estimate_available: bool
    estimand_comparable: bool
    instrument_strength: str
    conditional_strength: str
    rank_status: str
    exclusion_restriction: str
    sample_overlap: str
    causal_identification: str
    residual_mechanism_status: str
    mediation_proportion: float | None
    claim_ceiling: str
    bar_increment: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "exposure_label": self.exposure_label,
            "conditional_f_by_exposure": dict(self.conditional_f_by_exposure),
            "conditional_f_threshold": self.conditional_f_threshold,
            "estimate_available": self.estimate_available,
            "estimand_comparable": self.estimand_comparable,
            "instrument_strength": self.instrument_strength,
            "conditional_strength": self.conditional_strength,
            "rank_status": self.rank_status,
            "exclusion_restriction": self.exclusion_restriction,
            "sample_overlap": self.sample_overlap,
            "causal_identification": self.causal_identification,
            "residual_mechanism_status": self.residual_mechanism_status,
            "mediation_proportion": self.mediation_proportion,
            "claim_ceiling": self.claim_ceiling,
            "bar_increment": self.bar_increment,
        }


def issue_mvmr_identification_certificate(
    *,
    exposure_label: str,
    conditional_f_by_exposure: Mapping[str, float],
    conditional_f_threshold: float = 10.0,
    raw_mediation_proportion: float | None = None,
    estimand_comparable: bool = True,
    sample_overlap: str = "UNKNOWN",
) -> MRIdentificationCertificate:
    """Certify MVMR identification; suppress mediation proportion and emit RESIDUAL_MECHANISM_NOT_IDENTIFIED when weak."""
    if not conditional_f_by_exposure:
        return MRIdentificationCertificate(
            exposure_label=exposure_label,
            conditional_f_by_exposure={},
            conditional_f_threshold=conditional_f_threshold,
            estimate_available=False,
            estimand_comparable=estimand_comparable,
            instrument_strength="FAILED",
            conditional_strength="FAILED",
            rank_status="NOT_EVALUATED",
            exclusion_restriction="UNVERIFIED",
            sample_overlap=sample_overlap,
            causal_identification="NOT_ESTABLISHED",
            residual_mechanism_status="RESIDUAL_MECHANISM_NOT_IDENTIFIED",
            mediation_proportion=None,
            claim_ceiling="NO_SCIENTIFIC_CLAIM_UNIDENTIFIED",
        )

    f_vals = [float(v) for v in conditional_f_by_exposure.values()]
    all_strong = all(v >= conditional_f_threshold for v in f_vals)
    any_strong = any(v >= conditional_f_threshold for v in f_vals)

    if not all_strong:
        return MRIdentificationCertificate(
            exposure_label=exposure_label,
            conditional_f_by_exposure=dict(conditional_f_by_exposure),
            conditional_f_threshold=conditional_f_threshold,
            estimate_available=True,
            estimand_comparable=estimand_comparable,
            instrument_strength="PARTIAL" if any_strong else "FAILED",
            conditional_strength="FAILED",
            rank_status="EVALUATED",
            exclusion_restriction="UNVERIFIED",
            sample_overlap=sample_overlap,
            causal_identification="NOT_ESTABLISHED",
            residual_mechanism_status="RESIDUAL_MECHANISM_NOT_IDENTIFIED",
            mediation_proportion=None,
            claim_ceiling="ASSOCIATION_UNDER_ASSUMPTIONS",
        )

    return MRIdentificationCertificate(
        exposure_label=exposure_label,
        conditional_f_by_exposure=dict(conditional_f_by_exposure),
        conditional_f_threshold=conditional_f_threshold,
        estimate_available=True,
        estimand_comparable=estimand_comparable,
        instrument_strength="ADEQUATE",
        conditional_strength="PASSED",
        rank_status="EVALUATED",
        exclusion_restriction="UNVERIFIED",
        sample_overlap=sample_overlap,
        causal_identification="MODEL_CONDITIONAL_IDENTIFIED" if estimand_comparable else "NOT_ESTABLISHED",
        residual_mechanism_status="EVALUABLE_UNDER_MODEL_ASSUMPTIONS" if estimand_comparable else "RESIDUAL_MECHANISM_NOT_IDENTIFIED",
        mediation_proportion=raw_mediation_proportion if estimand_comparable else None,
        claim_ceiling="MODEL_CONDITIONAL" if estimand_comparable else "ASSOCIATION_ONLY",
    )


def ld_aware_anderson_rubin_test(
    beta_y: Sequence[float],
    se_y: Sequence[float],
    beta_x: Sequence[float],
    R: np.ndarray,
    *,
    beta_0: float = 0.0,
    ridge: float = 1e-6,
) -> dict[str, Any]:
    """LD-aware Anderson-Rubin test Q_AR(beta_0) = r^T Omega^{-1} r under correlated instruments."""
    by = np.asarray(beta_y, dtype=float)
    sy = np.asarray(se_y, dtype=float)
    bx = np.asarray(beta_x, dtype=float)
    R_arr = np.asarray(R, dtype=float)
    m = by.size
    if m == 0 or sy.shape != (m,) or bx.shape != (m,) or R_arr.shape != (m, m):
        raise ValueError("Incompatible input dimensions for LD-aware Anderson-Rubin test.")
    resid = by - float(beta_0) * bx
    Omega = np.outer(sy, sy) * R_arr + float(ridge) * np.eye(m)
    q_stat = float(resid @ np.linalg.solve(Omega, resid))
    p_val = float(stats.chi2.sf(max(0.0, q_stat), df=m))
    return {
        "q_ar": q_stat,
        "df": m,
        "p_value": p_val,
        "beta_0": float(beta_0),
        "ld_adjusted": True,
        "bar_increment": 0,
    }


@dataclass(frozen=True)
class MediationCompatibilityCertificate:
    matching_exposure_definitions: bool
    matching_target_populations: bool
    compatible_total_and_direct_estimands: bool
    compatible_locus_scope: bool
    instrument_strength_adequate: bool
    ld_covariance_handled: bool
    mediator_identified: bool
    bar_increment: int = 0

    @property
    def mediation_permitted(self) -> bool:
        return all((
            self.matching_exposure_definitions,
            self.matching_target_populations,
            self.compatible_total_and_direct_estimands,
            self.compatible_locus_scope,
            self.instrument_strength_adequate,
            self.ld_covariance_handled,
            self.mediator_identified,
        ))

    def to_dict(self) -> dict[str, Any]:
        return {
            "mediation_permitted": self.mediation_permitted,
            "matching_exposure_definitions": self.matching_exposure_definitions,
            "matching_target_populations": self.matching_target_populations,
            "compatible_total_and_direct_estimands": self.compatible_total_and_direct_estimands,
            "compatible_locus_scope": self.compatible_locus_scope,
            "instrument_strength_adequate": self.instrument_strength_adequate,
            "ld_covariance_handled": self.ld_covariance_handled,
            "mediator_identified": self.mediator_identified,
            "bar_increment": self.bar_increment,
        }

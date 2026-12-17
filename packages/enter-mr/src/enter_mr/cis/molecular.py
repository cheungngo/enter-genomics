"""MR-601, MR-607, MR-608: Molecular exposures, colocalization bridge, molecular proxy report, and CisMRStudy."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np

from enter_mr.cis.estimators import AssociationRepresentation, pc_gmm, pca_ivw
from enter_mr.cis.ld import LocalLDMatrix
from enter_mr.classical.ivw import ivw_estimate
from enter_mr.contracts.estimand import EstimandContract
from enter_mr.contracts.identification import IdentificationStatus
from enter_mr.contracts.results import MRResult


@dataclass(frozen=True)
class MolecularExposure:
    """MR-601: Molecular exposure contract separating measured abundance from target activity."""

    molecular_id: str
    gene_id: str
    molecular_class: str
    tissue: str
    cell_type: str
    assay_platform: str
    measurement_scale: str
    genome_build: str
    locus_definition: str
    qtl_dataset_id: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "molecular_id": self.molecular_id,
            "gene_id": self.gene_id,
            "molecular_class": self.molecular_class,
            "tissue": self.tissue,
            "cell_type": self.cell_type,
            "assay_platform": self.assay_platform,
            "measurement_scale": self.measurement_scale,
            "genome_build": self.genome_build,
            "locus_definition": self.locus_definition,
            "qtl_dataset_id": self.qtl_dataset_id,
        }


class ColocMethod(str, Enum):
    SUSIE_COLOC = "susie_coloc"
    HYPRCOLOC = "hyprcoloc"
    SMR_HEIDI = "smr_heidi"


class ColocEvidenceState(str, Enum):
    SHARED_SIGNAL_SUPPORTED = "shared_signal_supported"
    DISTINCT_SIGNALS_SUPPORTED = "distinct_signals_supported"
    INCONCLUSIVE = "inconclusive"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class ColocEvidence:
    method: ColocMethod
    state: ColocEvidenceState
    metric_name: str
    metric_value: float | None = None
    source_backend: str = "enter-coloc"

    def to_dict(self) -> dict[str, Any]:
        return {
            "method": self.method.value,
            "state": self.state.value,
            "metric_name": self.metric_name,
            "metric_value": self.metric_value,
            "source_backend": self.source_backend,
        }


@dataclass(frozen=True)
class MRColocAssessment:
    mr_supported: bool
    coloc_state: ColocEvidenceState
    permitted_interpretation: str
    colocalization_proves_mediation: bool = False

    def __post_init__(self) -> None:
        if self.colocalization_proves_mediation:
            raise ValueError("Invariant violated: Colocalization != Causal mediation (MR-607, ENT316).")

    def to_dict(self) -> dict[str, Any]:
        return {
            "mr_supported": self.mr_supported,
            "coloc_state": self.coloc_state.value,
            "permitted_interpretation": self.permitted_interpretation,
            "colocalization_proves_mediation": False,
        }


def mr_coloc_assessment(
    mr_result: MRResult,
    coloc_result: ColocEvidence | None,
    *,
    p_threshold: float = 0.05,
) -> MRColocAssessment:
    """MR-607: Evidence matrix enforcing Colocalization != Causal mediation (MT-066)."""
    if mr_result.identification == IdentificationStatus.WEAKLY_IDENTIFIED:
        return MRColocAssessment(
            mr_supported=False,
            coloc_state=coloc_result.state if coloc_result else ColocEvidenceState.UNAVAILABLE,
            permitted_interpretation="Causal estimate remains weakly identified",
        )
    if mr_result.p_value.is_missing or mr_result.identification in (
        IdentificationStatus.NOT_IDENTIFIED,
        IdentificationStatus.INSUFFICIENT_INFORMATION,
    ):
        return MRColocAssessment(
            mr_supported=False,
            coloc_state=coloc_result.state if coloc_result else ColocEvidenceState.UNAVAILABLE,
            permitted_interpretation="Genetic sharing without identified causal effect"
            if (coloc_result and coloc_result.state == ColocEvidenceState.SHARED_SIGNAL_SUPPORTED)
            else "Causal effect not identified",
        )

    mr_sig = mr_result.p_value.unwrap() < p_threshold
    cstate = coloc_result.state if coloc_result is not None else ColocEvidenceState.UNAVAILABLE

    if mr_sig and cstate == ColocEvidenceState.SHARED_SIGNAL_SUPPORTED:
        interp = "Compatible with a shared-signal causal explanation"
    elif mr_sig and cstate == ColocEvidenceState.DISTINCT_SIGNALS_SUPPORTED:
        interp = "LD-mediated alternative explanation requires investigation"
    elif mr_sig:
        interp = "Molecular localization unresolved"
    elif cstate == ColocEvidenceState.SHARED_SIGNAL_SUPPORTED:
        interp = "Sharing may exist without detectable causal influence"
    else:
        interp = "Neither MR association nor shared signal supported"

    return MRColocAssessment(mr_supported=mr_sig, coloc_state=cstate, permitted_interpretation=interp)


class MolecularProxyState(str, Enum):
    MOLECULAR_ASSOCIATION_ONLY = "MOLECULAR_ASSOCIATION_ONLY"
    CAUSAL_PROXY_COMPATIBLE = "CAUSAL_PROXY_COMPATIBLE"
    COREGULATION_UNRESOLVED = "COREGULATION_UNRESOLVED"
    SHARED_SIGNAL_UNRESOLVED = "SHARED_SIGNAL_UNRESOLVED"
    ASSAY_ARTIFACT_CONCERN = "ASSAY_ARTIFACT_CONCERN"
    PHARMACOLOGICAL_EQUIVALENCE_UNKNOWN = "PHARMACOLOGICAL_EQUIVALENCE_UNKNOWN"


@dataclass(frozen=True)
class MolecularProxyReport:
    """MR-608: Prevents converting a genetic molecular proxy into a therapeutic recommendation (ENT317/ENT318)."""

    exposure: MolecularExposure
    final_state: MolecularProxyState
    colocalization_status: str
    co_regulation_status: str
    pharmacological_equivalence: str = "UNKNOWN_GENETIC_PROXY_NOT_TREATMENT_EFFECT"
    activity_interpretation: str = "MEASURED_ABUNDANCE_NOT_ESTABLISHED_ACTIVITY"

    def to_dict(self) -> dict[str, Any]:
        return {
            "exposure": self.exposure.to_dict(),
            "final_state": self.final_state.value,
            "colocalization_status": self.colocalization_status,
            "co_regulation_status": self.co_regulation_status,
            "pharmacological_equivalence": self.pharmacological_equivalence,
            "activity_interpretation": self.activity_interpretation,
        }


class CisMRStudy:
    """Section 24.2: High-level correlated cis-MR study interface."""

    def __init__(
        self,
        gamma: np.ndarray,
        se_gamma: np.ndarray,
        Gamma: np.ndarray,
        se_Gamma: np.ndarray,
        ld: LocalLDMatrix,
        estimand: EstimandContract,
        *,
        molecular_exposure: MolecularExposure | None = None,
    ) -> None:
        self.gamma = np.asarray(gamma, dtype=np.float64)
        self.se_gamma = np.asarray(se_gamma, dtype=np.float64)
        self.Gamma = np.asarray(Gamma, dtype=np.float64)
        self.se_Gamma = np.asarray(se_Gamma, dtype=np.float64)
        self.ld = ld
        self.estimand = estimand
        self.molecular_exposure = molecular_exposure
        self.ld_audit = None
        self.results: dict[str, MRResult] = {}

    def validate_ld(self) -> dict[str, Any]:
        self.ld_audit = self.ld.to_metadata_dict()
        return self.ld_audit

    def estimate(self, methods: list[str] | None = None) -> dict[str, MRResult]:
        chosen = methods or ["generalized_ivw", "pca_ivw", "pc_gmm"]
        for m in chosen:
            if m == "generalized_ivw":
                self.results[m] = ivw_estimate(
                    self.gamma, self.se_gamma, self.Gamma, self.se_Gamma, self.estimand, signed_ld=self.ld.matrix
                )
            elif m == "pca_ivw":
                self.results[m] = pca_ivw(
                    self.gamma,
                    self.se_gamma,
                    self.Gamma,
                    self.se_Gamma,
                    self.ld,
                    self.estimand,
                    representation=AssociationRepresentation.MARGINAL,
                )
            elif m == "pc_gmm":
                self.results[m] = pc_gmm(
                    self.gamma, self.se_gamma, self.Gamma, self.se_Gamma, self.ld, self.estimand
                )
            else:
                raise ValueError(f"Unsupported cis-MR method in standalone mode: {m!r}")
        return dict(self.results)

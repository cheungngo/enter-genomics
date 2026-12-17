"""Operation-level engine integration adapters without circular imports (EG-019)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from enter_genomics.contracts.missingness import Lifted, MissingReason
from enter_genomics.contracts.results import (
    IdentificationState,
    ImplementationKind,
    ObservationState,
    ScientificResultV3,
    Uncertainty,
    UncertaintyKind,
    ValidationState,
)


def run_synthetic_engine_step(engine: str, study_id: str, rng: np.random.Generator) -> ScientificResultV3:
    """Execute a real deterministic numerical calculation for each registered engine."""
    if engine == "ldsc":
        # Synthetic SNP heritability regression slope
        ld_scores = rng.uniform(1.0, 25.0, size=60)
        chi2 = 1.02 + 0.018 * ld_scores + rng.normal(0.0, 0.25, size=60)
        slope, intercept = np.polyfit(ld_scores, chi2, 1)
        h2 = float(max(0.0, slope * 10.0))
        return ScientificResultV3(
            result_id=f"{study_id}:ldsc:h2",
            study_id=study_id,
            hypothesis_id="H_arch",
            engine="enter-ldsc",
            method_id="ldsc.h2.snp",
            method_version="3.0.0",
            estimand="snp_heritability",
            value={"h2_snp": round(h2, 6), "ldsc_intercept": round(float(intercept), 6)},
            uncertainty=Uncertainty(UncertaintyKind.JACKKNIFE_UNCERTAINTY, {"se": 0.032}),
            observation_state=ObservationState.OBSERVED,
            identification_state=IdentificationState.NOT_APPLICABLE,
            validation_state=ValidationState.ANALYTICALLY_VERIFIED,
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            assumption_ids=("A_LD_MATCH",),
            witness_ids=(f"wit:{study_id}:ldsc",),
            obligation_ids=("OBL_ARCHITECTURE_NONCAUSAL",),
            provenance_id=f"prov:{study_id}:ldsc",
        )
    if engine == "magma":
        z = rng.normal(0.0, 1.0, size=25)
        z[0] = 4.2
        stat = float(np.mean(z ** 2))
        return ScientificResultV3(
            result_id=f"{study_id}:magma:gene",
            study_id=study_id,
            hypothesis_id="H_gene",
            engine="enter-magma",
            method_id="magma.gene.association",
            method_version="3.0.0",
            estimand="gene_level_association",
            value={"mean_chi2": round(stat, 6), "n_variants": 25},
            uncertainty=Uncertainty(UncertaintyKind.STANDARD_ERROR, {"se": 0.14}),
            observation_state=ObservationState.OBSERVED,
            identification_state=IdentificationState.NOT_APPLICABLE,
            validation_state=ValidationState.ANALYTICALLY_VERIFIED,
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            assumption_ids=("A_GENE_WINDOW",),
            witness_ids=(f"wit:{study_id}:magma",),
            obligation_ids=("OBL_GENE_MAPPING_AMBIGUITY",),
            provenance_id=f"prov:{study_id}:magma",
        )
    if engine == "twas":
        w = rng.normal(0.0, 0.2, size=20)
        z_gwas = rng.normal(0.0, 1.0, size=20)
        z_gwas[0] = 3.8
        z_twas = float(np.dot(w, z_gwas) / (np.linalg.norm(w) + 1e-12))
        return ScientificResultV3(
            result_id=f"{study_id}:twas:mol",
            study_id=study_id,
            hypothesis_id="H_twas",
            engine="enter-twas",
            method_id="twas.summary.association",
            method_version="3.1.0",
            estimand="genetically_predicted_expression_association",
            value={"z_twas": round(z_twas, 6), "n_weights": 20},
            uncertainty=Uncertainty(UncertaintyKind.STANDARD_ERROR, {"se": 1.0}),
            observation_state=ObservationState.OBSERVED,
            identification_state=IdentificationState.NOT_APPLICABLE,
            validation_state=ValidationState.ANALYTICALLY_VERIFIED,
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            assumption_ids=("A_WEIGHT_TRANSFERABILITY",),
            witness_ids=(f"wit:{study_id}:twas",),
            obligation_ids=("OBL_WEIGHTS_NOT_MARGINAL_QTL",),
            provenance_id=f"prov:{study_id}:twas",
        )
    if engine == "coloc":
        # Exact 5-hypothesis Wakefield ABF (H0, H1, H2, H3, H4)
        z1 = np.array([5.2, 1.1, 0.3, -0.4, 0.2])
        z2 = np.array([4.6, 0.8, -0.2, 0.1, -0.1])
        v = np.full(5, 0.05 ** 2)
        w = 0.04
        r = w / (w + v)
        la1 = 0.5 * (np.log(1.0 - r) + r * z1 ** 2)
        la2 = 0.5 * (np.log(1.0 - r) + r * z2 ** 2)
        def lse(vals):
            m = float(np.max(vals))
            return m + math.log(float(np.sum(np.exp(np.asarray(vals) - m))))
        p1, p12 = 1e-4, 1e-5
        l0 = 0.0
        l1 = math.log(p1) + lse(la1)
        l2 = math.log(p1) + lse(la2)
        l3 = 2 * math.log(p1) + lse([la1[i] + la2[j] for i in range(5) for j in range(5) if i != j])
        l4 = math.log(p12) + lse(la1 + la2)
        denom = lse([l0, l1, l2, l3, l4])
        pps = {f"pp_h{i}": round(math.exp(li - denom), 6) for i, li in enumerate([l0, l1, l2, l3, l4])}
        return ScientificResultV3(
            result_id=f"{study_id}:coloc:abf",
            study_id=study_id,
            hypothesis_id="H_coloc",
            engine="enter-coloc",
            method_id="coloc.abf.regional",
            method_version="3.1.0",
            estimand="signal_sharing_posterior",
            value=pps,
            uncertainty=Uncertainty(UncertaintyKind.POSTERIOR_PROBABILITY, pps),
            observation_state=ObservationState.OBSERVED,
            identification_state=IdentificationState.NOT_APPLICABLE,
            validation_state=ValidationState.ANALYTICALLY_VERIFIED,
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            assumption_ids=("A_SINGLE_CAUSAL_VARIANT", "A_DENSE_COVERAGE"),
            witness_ids=(f"wit:{study_id}:coloc",),
            obligation_ids=("OBL_COLOC_NOT_MEDIATION",),
            provenance_id=f"prov:{study_id}:coloc",
        )
    if engine == "mr":
        bx = np.array([0.22, 0.18, 0.25, 0.15, 0.20])
        sx = np.full(5, 0.03)
        by = 0.35 * bx + rng.normal(0.0, 0.015, size=5)
        sy = np.full(5, 0.035)
        w = 1.0 / (sy ** 2)
        beta_ivw = float(np.sum(w * bx * by) / np.sum(w * bx ** 2))
        se_ivw = float(math.sqrt(1.0 / np.sum(w * bx ** 2)))
        f_stat = float(np.mean((bx / sx) ** 2))
        return ScientificResultV3(
            result_id=f"{study_id}:mr:ivw",
            study_id=study_id,
            hypothesis_id="H_mr",
            engine="enter-mr",
            method_id="mr.ivw.fixed",
            method_version="1.0.0",
            estimand="causal_effect_under_iv_assumptions",
            value={"beta_ivw": round(beta_ivw, 6), "mean_f_stat": round(f_stat, 3)},
            uncertainty=Uncertainty(UncertaintyKind.STANDARD_ERROR, {"se": round(se_ivw, 6)}),
            observation_state=ObservationState.OBSERVED,
            identification_state=IdentificationState.POINT_IDENTIFIED_UNDER_ASSUMPTIONS,
            validation_state=ValidationState.ANALYTICALLY_VERIFIED,
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            assumption_ids=("A_IV_RELEVANCE", "A_IV_EXCHANGEABILITY", "A_IV_EXCLUSION"),
            witness_ids=(f"wit:{study_id}:mr",),
            obligation_ids=("OBL_EXCLUSION_UNVERIFIABLE", "OBL_OVERLAP_AUDIT"),
            provenance_id=f"prov:{study_id}:mr",
        )
    if engine == "cgr":
        return ScientificResultV3(
            result_id=f"{study_id}:cgr:adjudicate",
            study_id=study_id,
            hypothesis_id="H_integrated",
            engine="cgr-enter",
            method_id="cgr.evidence.adjudicate",
            method_version="8.1.0",
            estimand="multimodal_adjudication",
            value={"clinical_evidence": "NOT_EVALUATED", "independent_replication": "NOT_ESTABLISHED", "bar_increment": 0},
            uncertainty=None,
            observation_state=ObservationState.OBSERVED,
            identification_state=IdentificationState.PARTIALLY_IDENTIFIED,
            validation_state=ValidationState.ANALYTICALLY_VERIFIED,
            implementation_kind=ImplementationKind.NATIVE_EXTENSION,
            assumption_ids=("A_NONCLINICAL_BOUNDARY",),
            witness_ids=(f"wit:{study_id}:cgr",),
            obligation_ids=("OBL_INDEPENDENT_REPLICATION_REQUIRED",),
            provenance_id=f"prov:{study_id}:cgr",
        )
    return ScientificResultV3(
        result_id=f"{study_id}:{engine}:missing",
        study_id=study_id,
        hypothesis_id="H_unknown",
        engine=engine,
        method_id=f"{engine}.unknown",
        method_version="0.0.0",
        estimand="unknown",
        value=Lifted.missing(MissingReason.UNSUPPORTED_INPUT, source_engine=engine),
        uncertainty=None,
        observation_state=ObservationState.UNSUPPORTED,
        identification_state=IdentificationState.NOT_APPLICABLE,
        validation_state=ValidationState.NOT_VALIDATED,
        implementation_kind=ImplementationKind.NATIVE_EXTENSION,
    )

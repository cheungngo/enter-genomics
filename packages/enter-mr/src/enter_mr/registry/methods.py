"""MR-506: Machine-readable estimator applicability and validated operating domain registry."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from enter_mr.contracts.results import ImplementationKind


@dataclass(frozen=True)
class MethodSpec:
    method_id: str
    family: str
    implementation_kind: ImplementationKind
    correlated_pleiotropy: str
    weak_instruments: str
    ld_aware: bool
    sample_covariance: str
    primary_role: str
    validated_domain: tuple[str, ...]
    outside_validated_domain: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "method_id": self.method_id,
            "family": self.family,
            "implementation_kind": self.implementation_kind.value,
            "correlated_pleiotropy": self.correlated_pleiotropy,
            "weak_instruments": self.weak_instruments,
            "ld_aware": self.ld_aware,
            "sample_covariance": self.sample_covariance,
            "primary_role": self.primary_role,
            "validated_domain": list(self.validated_domain),
            "outside_validated_domain": list(self.outside_validated_domain),
        }


METHOD_REGISTRY: dict[str, MethodSpec] = {
    "wald_ratio": MethodSpec(
        method_id="wald_ratio",
        family="classical",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="No general protection",
        weak_instruments="Fieller set preserves unbounded topology",
        ld_aware=False,
        sample_covariance="Delta method accepts C_XY",
        primary_role="Single-instrument ratio",
        validated_domain=("single_instrument", "valid_iv"),
        outside_validated_domain=("pleiotropy", "unknown_sample_overlap"),
    ),
    "ivw": MethodSpec(
        method_id="ivw",
        family="classical",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="No general protection",
        weak_instruments="Limited",
        ld_aware=False,
        sample_covariance="Requires extension",
        primary_role="Baseline",
        validated_domain=("independent_instruments", "strong_regime", "no_pleiotropy", "no_sample_overlap"),
        outside_validated_domain=("correlated_pleiotropy", "weak_instruments", "unknown_sample_overlap"),
    ),
    "generalized_ivw": MethodSpec(
        method_id="generalized_ivw",
        family="cis",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="No general protection",
        weak_instruments="Limited",
        ld_aware=True,
        sample_covariance="Outcome covariance Sigma_Y",
        primary_role="Correlated cis-MR baseline",
        validated_domain=("signed_ld_verified", "strong_regime", "no_pleiotropy"),
        outside_validated_domain=("ld_reference_mismatch", "correlated_pleiotropy"),
    ),
    "egger": MethodSpec(
        method_id="egger",
        family="classical_sensitivity",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="Conditional on InSIDE",
        weak_instruments="Sensitive (I^2_GX diagnostic)",
        ld_aware=False,
        sample_covariance="Requires extension",
        primary_role="Directional pleiotropy sensitivity",
        validated_domain=("independent_instruments", "inside_assumption", "high_i2_gx"),
        outside_validated_domain=("correlated_pleiotropy", "weak_instruments"),
    ),
    "weighted_median": MethodSpec(
        method_id="weighted_median",
        family="classical_sensitivity",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="Under >=50% valid weight condition",
        weak_instruments="Limited",
        ld_aware=False,
        sample_covariance="Not default",
        primary_role="Majority-valid sensitivity",
        validated_domain=("independent_instruments", "majority_valid_weight"),
        outside_validated_domain=("majority_invalid", "strong_ld"),
    ),
    "weighted_mode": MethodSpec(
        method_id="weighted_mode",
        family="classical_sensitivity",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="Under zero-modal-pleiotropy assumption",
        weak_instruments="Limited",
        ld_aware=False,
        sample_covariance="Not default",
        primary_role="Plurality-valid sensitivity",
        validated_domain=("independent_instruments", "zemp_assumption"),
        outside_validated_domain=("multimodal_pleiotropy", "strong_ld"),
    ),
    "anderson_rubin": MethodSpec(
        method_id="anderson_rubin",
        family="weak_instrument",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="Not robust to invalid instruments",
        weak_instruments="Exact weak-instrument robust under valid IV",
        ld_aware=True,
        sample_covariance="Supports Sigma_X, Sigma_Y, Sigma_XY",
        primary_role="Weak-instrument-robust confidence set",
        validated_domain=("valid_iv", "known_covariance"),
        outside_validated_domain=("horizontal_pleiotropy", "misspecified_covariance"),
    ),
    "mr_cml": MethodSpec(
        method_id="mr_cml",
        family="robust",
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        correlated_pleiotropy="Under model restrictions",
        weak_instruments="Method-dependent",
        ld_aware=False,
        sample_covariance="Version-dependent",
        primary_role="Invalid-instrument modeling (reference-first)",
        validated_domain=("independent_instruments", "plurality_valid"),
        outside_validated_domain=("reference_backend_unavailable",),
    ),
    "cause": MethodSpec(
        method_id="cause",
        family="robust",
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        correlated_pleiotropy="Explicit sharing model",
        weak_instruments="Genome-wide modeling",
        ld_aware=True,
        sample_covariance="Modeled within framework",
        primary_role="Causal versus sharing comparison (reference adapter)",
        validated_domain=("genome_wide_summary_statistics",),
        outside_validated_domain=("preselected_instruments_only", "reference_backend_unavailable"),
    ),
    "mr_apss": MethodSpec(
        method_id="mr_apss",
        family="robust",
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        correlated_pleiotropy="Background model",
        weak_instruments="Model-dependent",
        ld_aware=True,
        sample_covariance="Modeled",
        primary_role="Structure and selection (reference adapter)",
        validated_domain=("genome_wide_summary_statistics", "ldsc_background"),
        outside_validated_domain=("preselected_instruments_only", "reference_backend_unavailable"),
    ),
    "mraid": MethodSpec(
        method_id="mraid",
        family="robust",
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        correlated_pleiotropy="Explicit model",
        weak_instruments="Method-dependent",
        ld_aware=True,
        sample_covariance="Verify exact backend",
        primary_role="Joint instrument selection (reference adapter)",
        validated_domain=("exposure_and_outcome_ld_verified",),
        outside_validated_domain=("reference_backend_unavailable",),
    ),
    "mrbee": MethodSpec(
        method_id="mrbee",
        family="robust_mvmr",
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        correlated_pleiotropy="Model-dependent",
        weak_instruments="Explicit correction",
        ld_aware=False,
        sample_covariance="Explicit correction",
        primary_role="Bias-corrected MVMR (reference adapter)",
        validated_domain=("known_measurement_error_covariance",),
        outside_validated_domain=("reference_backend_unavailable",),
    ),
    "pca_ivw": MethodSpec(
        method_id="pca_ivw",
        family="cis",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="No general protection",
        weak_instruments="Diagnose separately",
        ld_aware=True,
        sample_covariance="Weighted LD projection",
        primary_role="Local correlated cis-MR projection",
        validated_domain=("signed_ld_verified", "predeclared_rank_policy"),
        outside_validated_domain=("post_hoc_rank_selection", "correlated_pleiotropy"),
    ),
    "pc_gmm": MethodSpec(
        method_id="pc_gmm",
        family="cis",
        implementation_kind=ImplementationKind.NATIVE_EXTENSION,
        correlated_pleiotropy="Overdispersion model only",
        weak_instruments="Weak-instrument robust via CUE-GMM",
        ld_aware=True,
        sample_covariance="Weighted LD projection",
        primary_role="Continuously updating principal-component GMM",
        validated_domain=("signed_ld_verified", "predeclared_rank_policy"),
        outside_validated_domain=("post_hoc_rank_selection",),
    ),
    "cis_mr_cml": MethodSpec(
        method_id="cis_mr_cml",
        family="cis",
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        correlated_pleiotropy="Conditional joint effects",
        weak_instruments="Diagnose separately",
        ld_aware=True,
        sample_covariance="Verify exact backend",
        primary_role="Local correlated instruments (reference-first)",
        validated_domain=("joint_association_representation", "signed_ld_verified"),
        outside_validated_domain=("untransformed_marginal_mixing", "reference_backend_unavailable"),
    ),
    "mr_link2": MethodSpec(
        method_id="mr_link2",
        family="cis",
        implementation_kind=ImplementationKind.OFFICIAL_BACKEND,
        correlated_pleiotropy="Infinitesimal independent pleiotropy model",
        weak_instruments="Model-dependent",
        ld_aware=True,
        sample_covariance="Verify exact backend",
        primary_role="Regional molecular MR (reference adapter)",
        validated_domain=("error_free_ld_approximation", "infinitesimal_pleiotropy"),
        outside_validated_domain=("correlated_pleiotropy", "reference_backend_unavailable"),
    ),
    "mvmr_ivw": MethodSpec(
        method_id="mvmr_ivw",
        family="multivariable",
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
        correlated_pleiotropy="Only through included exposures",
        weak_instruments="Requires conditional strength F",
        ld_aware=False,
        sample_covariance="Supports cross-exposure covariance",
        primary_role="Multivariable direct-effect baseline",
        validated_domain=("full_conditional_rank", "strong_conditional_instruments"),
        outside_validated_domain=("rank_deficient_exposures", "weak_conditional_strength"),
    ),
}


def get_method_spec(method_id: str) -> MethodSpec:
    if method_id not in METHOD_REGISTRY:
        raise KeyError(f"Unknown method_id in registry: {method_id!r}")
    return METHOD_REGISTRY[method_id]


def list_method_specs() -> list[dict[str, Any]]:
    return [spec.to_dict() for spec in METHOD_REGISTRY.values()]


# MR-419: Register native debiased_ivw explicitly in METHOD_REGISTRY
METHOD_REGISTRY["debiased_ivw"] = MethodSpec(
    method_id="debiased_ivw",
    family="robust",
    implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
    correlated_pleiotropy="No general protection",
    weak_instruments="Explicit weak-instrument bias correction under many weak instruments",
    ld_aware=False,
    sample_covariance="Independent instruments default",
    primary_role="Many-weak-instrument bias-corrected estimator",
    validated_domain=("independent_instruments", "many_weak_instruments", "no_pleiotropy"),
    outside_validated_domain=("correlated_pleiotropy", "strong_ld", "unknown_sample_overlap"),
)


@dataclass(frozen=True)
class MethodValidationRecord:
    """MR-422: Separate implementation status from analytical, numerical, calibration, and empirical validation."""

    method_id: str
    implementation_kind: str
    execution_availability: str
    analytical_validation: str
    numerical_equivalence: str
    statistical_calibration: str
    empirical_reproduction: str
    validation_level: str
    applicability_domain: tuple[str, ...]
    evidence_artifacts: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "method_id": self.method_id,
            "implementation_kind": self.implementation_kind,
            "execution_availability": self.execution_availability,
            "analytical_validation": self.analytical_validation,
            "numerical_equivalence": self.numerical_equivalence,
            "statistical_calibration": self.statistical_calibration,
            "empirical_reproduction": self.empirical_reproduction,
            "validation_level": self.validation_level,
            "applicability_domain": list(self.applicability_domain),
            "evidence_artifacts": list(self.evidence_artifacts),
        }


def get_validation_record(method_id: str) -> MethodValidationRecord:
    spec = get_method_spec(method_id)
    is_native = spec.implementation_kind in (
        ImplementationKind.NATIVE_REIMPLEMENTATION,
        ImplementationKind.NATIVE_EXTENSION,
    )
    return MethodValidationRecord(
        method_id=spec.method_id,
        implementation_kind=spec.implementation_kind.value,
        execution_availability="OPERATIONAL_NATIVE" if is_native else "CONTRACT_ONLY_EXTERNAL_RUNTIME",
        analytical_validation="PASSED_FIXTURES" if is_native else "NOT_RUN",
        numerical_equivalence="NOT_RUN",
        statistical_calibration="HARNESS_AVAILABLE" if is_native else "NOT_RUN",
        empirical_reproduction="NOT_RUN",
        validation_level="V2" if is_native else "V0",
        applicability_domain=spec.validated_domain,
    )


def verify_registry_completeness(public_estimators: tuple[str, ...]) -> tuple[bool, list[str]]:
    """MR-419: Verify every public estimator entry point is registered in METHOD_REGISTRY."""
    missing = [m for m in public_estimators if m not in METHOD_REGISTRY]
    return (len(missing) == 0), missing

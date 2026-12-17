"""ENTER-SIS 3.0 contract tests (EG-011..EG-015, EG-019)."""

from __future__ import annotations

import numpy as np
import pytest

from enter_genomics.contracts import (
    CanonicalVariant,
    ExchangeContractError,
    IdentificationState,
    ImplementationKind,
    InstrumentSet,
    Lifted,
    MarginalQTLStatistics,
    MatrixCertificate,
    MatrixCertificateError,
    MatrixKind,
    MissingReason,
    MissingnessViolationError,
    ObservationState,
    PredictionWeightSet,
    ScientificResultV3,
    SignalSharingEvidence,
    Uncertainty,
    UncertaintyKind,
    ValidationState,
    VariantUniverse,
    adapt_engine_missing,
    permute_ld_and_effects,
    reorient_alleles,
    validate_dense_coloc_universe,
    validate_mr_molecular_input,
)


def test_lifted_missingness_invariant_miss_ne_zero() -> None:
    m = Lifted.missing(MissingReason.NOT_IDENTIFIED, source_engine="enter-mr", detail="rank deficient")
    assert m.is_missing is True
    assert (m == 0.0) is False
    with pytest.raises(MissingnessViolationError):
        float(m)
    with pytest.raises(MissingnessViolationError):
        m.unwrap()
    with pytest.raises(MissingnessViolationError):
        Lifted.observed(None)  # type: ignore[arg-type]


def test_adapt_engine_missing_preserves_missingness() -> None:
    class FakeMissing:
        is_missing = True
        reason = "insufficient_coverage"
    adapted = adapt_engine_missing(FakeMissing(), source_engine="enter-coloc")
    assert adapted.is_missing
    assert adapted.witness is not None
    assert adapted.witness.reason == MissingReason.INSUFFICIENT_COVERAGE


def test_scientific_result_v3_recursively_frozen_and_bar_increment_zero() -> None:
    arr = np.array([1.0, 2.0])
    res = ScientificResultV3(
        result_id="r1",
        study_id="s1",
        hypothesis_id="h1",
        engine="enter-core",
        method_id="core.test",
        method_version="2.1.0",
        estimand="mean",
        value={"vec": arr},
        uncertainty=Uncertainty(UncertaintyKind.STANDARD_ERROR, {"se": 0.1}),
        observation_state=ObservationState.OBSERVED,
        identification_state=IdentificationState.NOT_APPLICABLE,
        validation_state=ValidationState.ANALYTICALLY_VERIFIED,
        implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
    )
    with pytest.raises(TypeError):
        res.value["vec"] = 0.0  # type: ignore[index]
    with pytest.raises(ValueError):
        res.value["vec"][0] = 99.0
    with pytest.raises(ValueError):
        ScientificResultV3(
            result_id="r_bad",
            study_id="s1",
            hypothesis_id="h1",
            engine="enter-core",
            method_id="core.test",
            method_version="2.1.0",
            estimand="mean",
            value=1.0,
            uncertainty=None,
            observation_state=ObservationState.OBSERVED,
            identification_state=IdentificationState.NOT_APPLICABLE,
            validation_state=ValidationState.NOT_VALIDATED,
            implementation_kind=ImplementationKind.NATIVE_REIMPLEMENTATION,
            bar_increment=1,
        )


def test_matrix_certificate_reorientation_permutation_and_tamper_detection() -> None:
    variants = [
        CanonicalVariant("GRCh38", "1", 100, "A", "G", "rs1"),
        CanonicalVariant("GRCh38", "1", 200, "C", "T", "rs2"),
        CanonicalVariant("GRCh38", "1", 300, "G", "A", "rs3"),
    ]
    u = VariantUniverse.from_variants("u1", variants, source_dataset="ds1")
    r_mat = np.array([[1.0, 0.5, -0.2], [0.5, 1.0, 0.3], [-0.2, 0.3, 1.0]])
    betas = np.array([0.4, -0.2, 0.1])
    cert = MatrixCertificate.issue(r_mat, matrix_id="ld1", matrix_kind=MatrixKind.SIGNED_LD_R, universe=u, reference_population="EUR")
    cert.verify(r_mat, u, expected_kind=MatrixKind.SIGNED_LD_R)

    # EG-MT-014: Byte tampering invalidates certificate
    tampered = r_mat.copy()
    tampered[0, 1] = 0.5001
    with pytest.raises(MatrixCertificateError):
        cert.verify(tampered, u)

    # EG-MT-004: Signed LD cannot silently pass as SQUARED_LD_R2
    with pytest.raises(MatrixCertificateError):
        cert.verify(r_mat, u, expected_kind=MatrixKind.SQUARED_LD_R2)

    # EG-MT-002: Co-transform R' = D R D and beta' = D beta preserves quadratic form beta^T R beta
    r_flip, b_flip, v_flip, cert_flip = reorient_alleles(r_mat, betas, variants, [True, False, True], cert)
    assert np.isclose(betas @ r_mat @ betas, b_flip @ r_flip @ b_flip)
    assert cert_flip.parent_certificate == cert.matrix_sha256

    # EG-MT-001: Co-transform permutation R' = P R P^T and beta' = P beta preserves quadratic form
    r_perm, b_perm, v_perm, cert_perm = permute_ld_and_effects(r_mat, betas, variants, [2, 0, 1], cert)
    assert np.isclose(betas @ r_mat @ betas, b_perm @ r_perm @ b_perm)

    # EG-MT-003: Reoriented LD with original universe must be rejected
    with pytest.raises(MatrixCertificateError):
        cert_flip.verify(r_flip, u)


def test_exchange_contracts_twas_to_mr_and_thinned_coloc_rejection() -> None:
    variants = [CanonicalVariant("GRCh38", "1", 100 + i * 10, "A", "G") for i in range(5)]
    u_mr = VariantUniverse.from_variants("u_mr", variants, source_dataset="exp", selection_history=("clumping",), role="mr_thinned_instruments")
    pw = PredictionWeightSet("m1", "GENE1", u_mr, (0.1,) * 5, Lifted.observed(0.15))
    qtl = MarginalQTLStatistics("qtl1", "GENE1", u_mr, (0.1,) * 5, (0.02,) * 5)

    # EG-MT-015: Prediction weights rejected by MR
    with pytest.raises(ExchangeContractError):
        validate_mr_molecular_input(pw)
    assert validate_mr_molecular_input(qtl) is qtl

    # EG-MT-016: Thinned MR universe rejected by dense coloc
    with pytest.raises(ExchangeContractError):
        validate_dense_coloc_universe(u_mr)

    # EG-MT-017: Weak joint posterior retains conditional guard
    sig = SignalSharingEvidence("reg1", u_mr, 0.70, 0.10, 0.10, 0.02, 0.08, coverage_fraction=0.95)
    assert sig.conditional_h4_given_h34.is_missing is True

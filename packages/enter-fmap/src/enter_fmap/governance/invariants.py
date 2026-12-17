"""Self-contained mandatory verification gates (GATE-001 through GATE-020)."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from enter_fmap.contracts.calibration import CalibrationAssessment, CalibrationStatus
from enter_fmap.contracts.certification import ClaimCertificate, Decision, ExecutionStatus
from enter_fmap.contracts.evidence import EvidenceBundle
from enter_fmap.contracts.governance import GovernanceDecision
from enter_fmap.contracts.identification import EquivalenceKind, EquivalenceWitness
from enter_fmap.contracts.identity import MethodIdentity, MethodStatus
from enter_fmap.contracts.missingness import MissingnessState, MissingWitness
from enter_fmap.contracts.numerical import MatrixPropertyStatus, NumericalAssessment
from enter_fmap.contracts.verification import GateOutcome, VerificationReport
from enter_fmap.diagnostics.numerical import assess_matrix_representation
from enter_fmap.exceptions import (
    CertificationError,
    EquivalenceContractError,
    ExperimentalPromotionError,
    MissingnessViolationError,
    NumericalContractError,
    ScientificInvariantError,
    UnsupportedMethodIdentityError,
)
from enter_fmap.provenance.records import count_independent_evidence
from enter_fmap.registry.loader import find_package_root, verify_registries
from enter_fmap.version import BAR_INCREMENT


def _must_raise(fn, exc_type: type[Exception]) -> bool:
    try:
        fn()
    except exc_type:
        return True
    except Exception:
        return False
    return False


def verify_all_gates(package_root: Path | None = None) -> VerificationReport:
    """Run all core ENTER-FMAP scientific invariant gates without relying on Python assert."""
    root = package_root or find_package_root()
    outcomes: list[GateOutcome] = []

    outcomes.append(GateOutcome("GATE-001", BAR_INCREMENT == 0, "Package imported and BAR_INCREMENT == 0."))

    reg = verify_registries(root)
    outcomes.append(
        GateOutcome("GATE-003", reg["ok"], f"Registries verified ({len(reg['present'])} present, {len(reg['missing'])} missing).")
    )

    miss_guard = _must_raise(
        lambda: MissingWitness("beta", MissingnessState.NOT_MEASURED, observed_value=0.0),
        MissingnessViolationError,
    )
    outcomes.append(GateOutcome("GATE-004", miss_guard, "Typed missingness rejects zero coercion."))

    zero_ok = MissingWitness("beta", MissingnessState.OBSERVED_ZERO, observed_value=0.0).is_observed_zero
    outcomes.append(GateOutcome("GATE-005", zero_ok, "OBSERVED_ZERO preserved distinctly from missing."))

    id_guard = _must_raise(
        lambda: MethodIdentity(id="FMAP-R1", status=MethodStatus.STABLE_INFRASTRUCTURE, implementation_verified=False),
        UnsupportedMethodIdentityError,
    )
    outcomes.append(GateOutcome("GATE-006", id_guard, "Unsupported method identity promotion rejected."))

    exp_guard = _must_raise(
        lambda: GovernanceDecision(experimental=True, promotable=True),
        ExperimentalPromotionError,
    )
    outcomes.append(GateOutcome("GATE-007", exp_guard, "Experimental promotion blocked."))

    cert_guard = _must_raise(
        lambda: ClaimCertificate(claim_id="C1", claim_statement="x", decision=Decision.CERTIFIED),
        CertificationError,
    )
    outcomes.append(GateOutcome("GATE-008", cert_guard, "Unqualified CERTIFIED certificate rejected."))

    dedup = count_independent_evidence(["src-1", "src-1", "src-2"])
    outcomes.append(GateOutcome("GATE-010", dedup["independent_source_count"] == 2, "Duplicate evidence does not inflate counts."))

    num_guard = _must_raise(
        lambda: NumericalAssessment(modification_status=MatrixPropertyStatus.MODIFIED),
        NumericalContractError,
    )
    outcomes.append(GateOutcome("GATE-011", num_guard, "Numerical modification requires transformation witnesses."))

    eq_guard = _must_raise(
        lambda: EquivalenceWitness("w1", EquivalenceKind.APPROXIMATE_SIMILARITY, ("a", "b"), "scope", transitivity_assumed=True),
        EquivalenceContractError,
    )
    outcomes.append(GateOutcome("GATE-012", eq_guard, "Approximate similarity cannot assume transitivity."))

    causal_guard = _must_raise(lambda: GovernanceDecision(causal_promotion=True), ScientificInvariantError)
    outcomes.append(GateOutcome("GATE-014", causal_guard, "Automatic causal promotion blocked."))

    clinical_guard = _must_raise(lambda: GovernanceDecision(clinical_promotion=True), ScientificInvariantError)
    outcomes.append(GateOutcome("GATE-015", clinical_guard, "Automatic clinical promotion blocked."))

    cal_guard = _must_raise(
        lambda: CalibrationAssessment(status=CalibrationStatus.NOT_ASSESSED, coverage_guarantee="95%"),
        ScientificInvariantError,
    )
    outcomes.append(GateOutcome("GATE-016", cal_guard, "Runtime scientific guards active under python -O."))

    # Rank-deficient PSD matrix check (FMAP-B004)
    rank1 = np.array([[1.0, 1.0], [1.0, 1.0]])
    na = assess_matrix_representation(rank1)
    outcomes.append(
        GateOutcome("GATE-017", na.representation_status is MatrixPropertyStatus.RANK_DEFICIENT_VALID, "Rank-deficient PSD distinguished from corruption.")
    )

    fail_excl_guard = _must_raise(
        lambda: EvidenceBundle(
            result_id="r1",
            method=MethodIdentity("FMAP-R4"),
            execution_status=ExecutionStatus.EXECUTION_FAILED,
            certification_decision=Decision.EXCLUDED,
        ),
        CertificationError,
    )
    outcomes.append(GateOutcome("GATE-020", fail_excl_guard, "Execution failure cannot be reported as scientific exclusion."))

    errors = tuple(f"{o.gate_id}: {o.detail}" for o in outcomes if not o.passed)
    return VerificationReport(
        target_id="enter-fmap-gates",
        passed=len(errors) == 0,
        checks=tuple(outcomes),
        errors=errors,
        bar_increment=0,
    )

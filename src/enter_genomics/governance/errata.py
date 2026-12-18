"""Append-only scientific errata registry and structural claim-requirement linter (EG-705 / EG-710 / EG-715).

Implements:
- Append-only ClaimErratum records ``ERR-001`` through ``ERR-010`` (EG-715), including
  the permanent withdrawal of ``EG-ALG-05`` and Companion Host A/B/C separation (EG-705).
- Structural claim-requirement validation (``ENTER-CLAIM-LINT`` / EG-710) enforcing
  that a single scalar metric (e.g., p-value, PP.H4, R^2, or F-stat) is structurally
  insufficient for causal or clinical promotion.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from enter_genomics.version import BAR_INCREMENT


@dataclass(frozen=True)
class ClaimErratum:
    erratum_id: str
    target_id: str
    status: str
    summary: str
    supersedes: str | None = None
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must remain 0 (INV-001).")
        if not self.erratum_id.strip() or not self.target_id.strip():
            raise ValueError("ClaimErratum requires non-empty erratum_id and target_id.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "erratum_id": self.erratum_id,
            "target_id": self.target_id,
            "status": self.status,
            "summary": self.summary,
            "supersedes": self.supersedes,
            "bar_increment": self.bar_increment,
        }


CANONICAL_ERRATA: tuple[ClaimErratum, ...] = (
    ClaimErratum(
        "ERR-001", "GATE-A-B-C", "CORRECTED",
        "Replaced integer package-count checks (==7) with exact set-membership equality separating P_migration, P_workspace, and P_legacy.",
    ),
    ClaimErratum(
        "ERR-002", "GATE-P", "CORRECTED",
        "Gate P now requires status=PASSED, executed=True, and evidence_verified=True for every profile-required gate; unwitnessed NOT_APPLICABLE fails.",
    ),
    ClaimErratum(
        "ERR-003", "EG-ALG-05", "WITHDRAWN",
        "EG-ALG-05 permanently withdrawn and retyped; zero genomic mapping permitted from non-applicable source claim (EG-705).",
    ),
    ClaimErratum(
        "ERR-004", "HOST-C-COMPANION", "DOCUMENTARY_ONLY",
        "Companion Host A/B/C items are strictly documentary-only and excluded from genomic estimator transfer (EG-705).",
    ),
    ClaimErratum(
        "ERR-005", "ENTER-FIBRE-MINIMAX", "CORRECTED",
        "Corrected bounded-fibre point identification to include boundary singleton ||A^+ y||_2 = R and strengthened scalar minimax to exact equality M = Phi.",
    ),
    ClaimErratum(
        "ERR-006", "ENTER-REUSE-BUDGET", "CORRECTED",
        "Adaptive history-dependent alpha_k yields conditional Gaussianity (CONDITIONALLY_GAUSSIAN), not unconditional independence; terminal allocation C_rem == alpha_k handled without division by zero.",
    ),
    ClaimErratum(
        "ERR-007", "ENTER-CHRONO-DAG", "CORRECTED",
        "Separated COMPATIBLE, PRECEDES, DIRECT_EDGE, REACHABLE; r_13 = 0 implies zero linear correlation (not general independence); triplewise PSD does not imply global PSD.",
    ),
    ClaimErratum(
        "ERR-008", "ENTER-MULTIWIDTH", "CORRECTED",
        "Split into MultiWidth-A/B/C; spectral-gap condition failure yields GAP_CONDITION_NOT_SATISFIED (not proven instability); convex-hull interior points emit HULL_MEMBERSHIP_WITNESSED without 0/0.",
    ),
    ClaimErratum(
        "ERR-009", "GEOMETRY-ESTIMABILITY", "CORRECTED",
        "Replaced absolute contrast inner-product threshold with scale-invariant rho_c = ||P_{ker A} c||_2 / ||c||_2 and added ZERO_TARGET and NUMERICAL_RANK_UNRESOLVED states.",
    ),
    ClaimErratum(
        "ERR-010", "EVIDENCE-DEPENDENCE", "CORRECTED",
        "Missing overlap edges in EvidenceGraph denote UNKNOWN_DEPENDENCE, never VERIFIED_INDEPENDENT without an explicit independence witness.",
    ),
)


def list_canonical_errata() -> list[dict[str, Any]]:
    return [e.to_dict() for e in CANONICAL_ERRATA]


def check_claim_requirements(
    *,
    claim_level: str,
    supporting_evidence_fields: Sequence[str],
    has_identification_audit: bool = False,
    has_independence_audit: bool = False,
    has_sensitivity_audit: bool = False,
    has_clinical_validation: bool = False,
) -> dict[str, Any]:
    """Structural single-scalar insufficiency check (ENTER-CLAIM-LINT / EG-710)."""
    level = claim_level.strip().upper()
    fields = tuple(sorted(set(str(f).strip() for f in supporting_evidence_fields if str(f).strip())))
    violations: list[str] = []

    if level in {"CAUSAL", "CAUSAL_CLAIM", "CLINICAL", "CLINICAL_CLAIM"}:
        if len(fields) <= 1:
            violations.append(
                f"Single-scalar insufficiency (EG-710): {level} claim cannot be supported by <=1 metric ({list(fields)})."
            )
        if not has_identification_audit:
            violations.append(f"{level} claim requires an executed identification audit.")
        if not has_independence_audit:
            violations.append(f"{level} claim requires an executed evidence-independence audit.")
        if not has_sensitivity_audit:
            violations.append(f"{level} claim requires an executed sensitivity/robustness audit.")
    if level in {"CLINICAL", "CLINICAL_CLAIM"} and not has_clinical_validation:
        violations.append("CLINICAL claim cannot be promoted without independent clinical validation (INV-008).")

    return {
        "claim_level": level,
        "supporting_evidence_fields": list(fields),
        "sufficient": len(violations) == 0,
        "violations": violations,
        "bar_increment": BAR_INCREMENT,
    }

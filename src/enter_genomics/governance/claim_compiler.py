"""Formal Claim Compiler (ENTER-SIS 4.0 / Section 15).

Adjudicates scientific claims against C0-C8 typed evidence categories, blocks
unsupported clinical/causal escalation (C7/C8 from computational-only runs),
and prevents hardcoded narrative labels from outrunning underlying evidence.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.version import BAR_INCREMENT


class ClaimLevel(str, Enum):
    C0_MEASUREMENT_AVAILABILITY = "C0"
    C1_DESCRIPTIVE_OBSERVATION = "C1"
    C2_STATISTICAL_ASSOCIATION = "C2"
    C3_ROBUST_STATISTICAL_ASSOCIATION = "C3"
    C4_SHARED_GENETIC_SIGNAL = "C4"
    C5_MODEL_CONDITIONAL_CAUSAL = "C5"
    C6_INDEPENDENTLY_REPLICATED = "C6"
    C7_EXPERIMENTAL_BIOLOGICAL = "C7"
    C8_CLINICAL_EVIDENCE = "C8"


class ClaimStatus(str, Enum):
    SUPPORTED = "SUPPORTED"
    PROVISIONAL = "PROVISIONAL"
    BLOCKED = "BLOCKED"


PROHIBITED_COMPUTATIONAL_LABELS: frozenset[str] = frozenset({
    "PRIMARY_CAUSAL_ANCHOR",
    "TRANS_ANCESTRY_CLOSED",
    "PAN_CORTICAL_COLLAPSE",
    "CONTRAINDICATED_UNBUFFERED_EXCITOTOXIC_RISK",
    "NO_RESIDUAL_AMPK_SIRT1",
    "CONFIRMED_TRANS_ANCESTRY_BRIDGE",
})

LABEL_REMEDIATION_MAP: Mapping[str, str] = {
    "CONFIRMED_TRANS_ANCESTRY_BRIDGE": "CROSS_ANCESTRY_SHARED_LOCUS_CANDIDATE",
    "TRANS_ANCESTRY_CLOSED": "CROSS_PHENOTYPE_BRIDGE_SUPPORTED",
    "CONCORDANT_NO_HET": "NO_DETECTED_HETEROGENEITY",
    "NULL_CIS_EQTL_MEDIATION": "NO_SUPPORTED_SHARED_SIGNAL_IN_EVALUATED_MODEL",
    "PRIMARY_CAUSAL_ANCHOR": "PRIORITIZED_MOLECULAR_CANDIDATE",
    "NO_RESIDUAL_AMPK_SIRT1": "RESIDUAL_MECHANISM_NOT_IDENTIFIED",
}


@dataclass(frozen=True)
class ClaimCompilationResult:
    claim_text: str
    requested_level: ClaimLevel
    status: ClaimStatus
    supported: tuple[str, ...]
    unresolved: tuple[str, ...]
    permitted_statement: str
    prohibited_statement: str
    blocking_reasons: tuple[str, ...]
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim_text": self.claim_text,
            "requested_level": self.requested_level.value,
            "status": self.status.value,
            "supported": list(self.supported),
            "unresolved": list(self.unresolved),
            "permitted_statement": self.permitted_statement,
            "prohibited_statement": self.prohibited_statement,
            "blocking_reasons": list(self.blocking_reasons),
            "bar_increment": self.bar_increment,
        }


def compile_claim(
    *,
    claim_text: str,
    requested_level: ClaimLevel,
    supported_evidence: Sequence[str],
    unresolved_obligations: Sequence[str],
    permitted_statement: str,
    prohibited_statement: str,
    computational_only: bool = True,
    independent_replication_confirmed: bool = False,
    unique_mediator_resolved: bool = False,
) -> ClaimCompilationResult:
    """Compile and adjudicate a scientific claim against formal evidence requirements."""
    reasons: list[str] = []

    if computational_only and requested_level in (ClaimLevel.C7_EXPERIMENTAL_BIOLOGICAL, ClaimLevel.C8_CLINICAL_EVIDENCE):
        reasons.append(
            f"Computational-only evidence cannot automatically generate {requested_level.value} "
            "(experimental biological or clinical evidence)."
        )

    for forbidden in PROHIBITED_COMPUTATIONAL_LABELS:
        if forbidden in claim_text:
            reasons.append(
                f"Prohibited hardcoded narrative label '{forbidden}' detected; "
                f"use '{LABEL_REMEDIATION_MAP.get(forbidden, 'bounded evidence label')}' instead."
            )

    if requested_level == ClaimLevel.C6_INDEPENDENTLY_REPLICATED and not independent_replication_confirmed:
        reasons.append("C6 requires confirmed independent participant replication (shared-control / composite GWAS insufficient).")

    if requested_level == ClaimLevel.C5_MODEL_CONDITIONAL_CAUSAL and not unique_mediator_resolved and unresolved_obligations:
        reasons.append("Causal mediator attribution blocked while competing molecular obligations remain open.")

    if unresolved_obligations and requested_level in (
        ClaimLevel.C5_MODEL_CONDITIONAL_CAUSAL,
        ClaimLevel.C6_INDEPENDENTLY_REPLICATED,
        ClaimLevel.C7_EXPERIMENTAL_BIOLOGICAL,
        ClaimLevel.C8_CLINICAL_EVIDENCE,
    ):
        reasons.append(f"Open unresolved obligations: {', '.join(unresolved_obligations)}")

    if reasons:
        status = ClaimStatus.BLOCKED
    elif unresolved_obligations:
        status = ClaimStatus.PROVISIONAL
    else:
        status = ClaimStatus.SUPPORTED

    return ClaimCompilationResult(
        claim_text=claim_text,
        requested_level=requested_level,
        status=status,
        supported=tuple(supported_evidence),
        unresolved=tuple(unresolved_obligations),
        permitted_statement=permitted_statement,
        prohibited_statement=prohibited_statement,
        blocking_reasons=tuple(reasons),
        bar_increment=BAR_INCREMENT,
    )


def audit_handoff_payload(payload: Mapping[str, Any]) -> None:
    """Reject unsupported clinical flags or prohibited labels in machine-readable handoffs."""
    for key, val in payload.items():
        if key == "high_cps_contraindicated_unbuffered_arm1" and bool(val):
            raise ScientificInvariantError("CLAIM_COMPILER_VIOLATION", 
                "Handoff payload sets high_cps_contraindicated_unbuffered_arm1=True without clinical evidence."
            )
        if isinstance(val, str) and val in PROHIBITED_COMPUTATIONAL_LABELS:
            raise ScientificInvariantError("CLAIM_COMPILER_VIOLATION", 
                f"Handoff field '{key}' carries prohibited label '{val}'."
            )

"""Claim-specific certification contracts (L6 — Claims, FMAP-R4 / ENTER-Cert)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_fmap.exceptions import CertificationError


class Decision(str, Enum):
    CERTIFIED = "certified"
    EXCLUDED = "excluded"
    INCONCLUSIVE = "inconclusive"


class ExecutionStatus(str, Enum):
    NOT_EXECUTED = "not_executed"
    COMPLETED = "completed"
    NOT_ASSESSED = "not_assessed"
    NOT_APPLICABLE = "not_applicable"
    INVALID_INPUT = "invalid_input"
    UNSUPPORTED = "unsupported"
    EXECUTION_FAILED = "execution_failed"


class CertificationClass(str, Enum):
    C0_ARTIFACT_INTEGRITY = "C0"
    C1_SCHEMA_VALIDITY = "C1"
    C2_NUMERICAL_CONTRACT = "C2"
    C3_MATHEMATICAL_STATEMENT = "C3"
    C4_STATISTICAL_UNCERTAINTY = "C4"
    C5_EMPIRICAL_CALIBRATION = "C5"
    C6_INDEPENDENT_REPLICATION = "C6"


@dataclass(frozen=True)
class ClaimCertificate:
    """Typed, claim-specific certificate prohibiting unqualified CERTIFIED outputs."""

    claim_id: str
    claim_statement: str
    decision: Decision
    scope: str = ""
    certification_class: CertificationClass = CertificationClass.C0_ARTIFACT_INTEGRITY
    evidence_refs: tuple[str, ...] = ()
    verification_witnesses: tuple[str, ...] = ()
    assumptions: tuple[str, ...] = ()
    proof_obligations: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()
    method_id: str | None = None
    source_revision: str | None = None
    experimental: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.claim_id, str) or not self.claim_id.strip():
            raise CertificationError("A non-empty claim_id is required.")
        if not isinstance(self.claim_statement, str) or not self.claim_statement.strip():
            raise CertificationError("A non-empty claim_statement is required.")
        if not isinstance(self.decision, Decision):
            raise CertificationError(f"Invalid Decision: {self.decision!r}")
        if self.decision is Decision.CERTIFIED:
            if not self.scope.strip():
                raise CertificationError(
                    "CERTIFIED decision requires an explicit verification scope (FMAP-INV-019)."
                )
            if not self.evidence_refs:
                raise CertificationError(
                    "CERTIFIED decision requires non-empty evidence_refs (FMAP-INV-015)."
                )
            if not self.verification_witnesses:
                raise CertificationError(
                    "CERTIFIED decision requires non-empty verification_witnesses (FMAP-INV-015)."
                )

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim_id": self.claim_id,
            "claim_statement": self.claim_statement,
            "decision": self.decision.value,
            "scope": self.scope,
            "certification_class": self.certification_class.value,
            "evidence_refs": list(self.evidence_refs),
            "verification_witnesses": list(self.verification_witnesses),
            "assumptions": list(self.assumptions),
            "proof_obligations": list(self.proof_obligations),
            "limitations": list(self.limitations),
            "method_id": self.method_id,
            "source_revision": self.source_revision,
            "experimental": self.experimental,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ClaimCertificate":
        return cls(
            claim_id=str(data["claim_id"]),
            claim_statement=str(data["claim_statement"]),
            decision=Decision(data["decision"]),
            scope=str(data.get("scope", "")),
            certification_class=CertificationClass(data.get("certification_class", "C0")),
            evidence_refs=tuple(data.get("evidence_refs", ())),
            verification_witnesses=tuple(data.get("verification_witnesses", ())),
            assumptions=tuple(data.get("assumptions", ())),
            proof_obligations=tuple(data.get("proof_obligations", ())),
            limitations=tuple(data.get("limitations", ())),
            method_id=data.get("method_id"),
            source_revision=data.get("source_revision"),
            experimental=bool(data.get("experimental", True)),
        )

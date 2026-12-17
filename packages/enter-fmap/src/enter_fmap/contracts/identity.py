"""Method identity and evidence origin contracts (L1 — Identity)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from enter_fmap.exceptions import UnsupportedMethodIdentityError


class MethodStatus(str, Enum):
    EXPERIMENTAL = "experimental"
    RESEARCH_PROPOSAL = "research_proposal"
    STABLE_INFRASTRUCTURE = "stable_infrastructure"
    EXTERNAL_ADAPTER = "external_adapter"


class EvidenceOrigin(str, Enum):
    ABSTRACT_FIXTURE = "abstract_fixture"
    SYNTHETIC = "synthetic"
    EMPIRICAL = "empirical"
    EXTERNAL_REPORT = "external_report"
    UNKNOWN = "unknown"


KNOWN_RESEARCH_PROGRAMS: frozenset[str] = frozenset({
    "FMAP-R1",
    "FMAP-R2",
    "FMAP-R3",
    "FMAP-R4",
})


@dataclass(frozen=True)
class MethodIdentity:
    """Explicit identity of the method or research program producing an artifact."""

    id: str
    status: MethodStatus = MethodStatus.EXPERIMENTAL
    implementation_verified: bool = False
    name: str | None = None
    version: str | None = None
    external_source: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise UnsupportedMethodIdentityError("MethodIdentity.id must be a non-empty string.")
        if not isinstance(self.status, MethodStatus):
            raise UnsupportedMethodIdentityError(f"Unsupported MethodStatus: {self.status!r}")
        if (
            self.id in KNOWN_RESEARCH_PROGRAMS
            and self.status is MethodStatus.STABLE_INFRASTRUCTURE
            and not self.implementation_verified
        ):
            raise UnsupportedMethodIdentityError(
                f"Research program {self.id!r} cannot claim STABLE_INFRASTRUCTURE without verified implementation."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "status": self.status.value,
            "implementation_verified": self.implementation_verified,
            "external_source": self.external_source,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MethodIdentity":
        return cls(
            id=str(data.get("id", "")),
            status=MethodStatus(data["status"]),
            implementation_verified=bool(data.get("implementation_verified", False)),
            name=data.get("name"),
            version=data.get("version"),
            external_source=data.get("external_source"),
        )

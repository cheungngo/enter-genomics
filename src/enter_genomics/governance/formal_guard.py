"""Formal verification quarantine, dependency tier monotonicity, and research-note production guard (EG-821, EG-824, ALG-R4-04)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

from enter_genomics.version import BAR_INCREMENT


class FormalVerificationStatus(str, Enum):
    SPECIFICATION_ONLY = "SPECIFICATION_ONLY"
    SOURCE_PRESENT = "SOURCE_PRESENT"
    UNCOMPILED = "UNCOMPILED"
    UNVERIFIED = "UNVERIFIED"
    BUILD_FAILED = "BUILD_FAILED"
    BUILD_SUCCEEDED = "BUILD_SUCCEEDED"
    KERNEL_REPLAYED = "KERNEL_REPLAYED"
    DEPENDENCIES_VERIFIED = "DEPENDENCIES_VERIFIED"


_FORMAL_RANK: dict[FormalVerificationStatus, int] = {
    FormalVerificationStatus.BUILD_FAILED: 0,
    FormalVerificationStatus.UNVERIFIED: 1,
    FormalVerificationStatus.UNCOMPILED: 2,
    FormalVerificationStatus.SPECIFICATION_ONLY: 3,
    FormalVerificationStatus.SOURCE_PRESENT: 4,
    FormalVerificationStatus.BUILD_SUCCEEDED: 5,
    FormalVerificationStatus.KERNEL_REPLAYED: 6,
    FormalVerificationStatus.DEPENDENCIES_VERIFIED: 7,
}


@dataclass(frozen=True)
class FormalArtifactRecord:
    """Explicit formal artifact record preventing source presence from masquerading as proof verification (EG-821)."""

    artifact_id: str
    theorem_id: str
    source_digest: str
    status: FormalVerificationStatus
    toolchain_version: str = "UNSPECIFIED"
    dependency_versions: tuple[tuple[str, str], ...] = ()
    build_log_digest: str | None = None
    replay_command: str | None = None
    admitted_assumptions: tuple[str, ...] = ()
    outstanding_obligations: tuple[str, ...] = ()
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must always be 0.")
        if self.status in {FormalVerificationStatus.KERNEL_REPLAYED, FormalVerificationStatus.DEPENDENCIES_VERIFIED}:
            if not self.build_log_digest or not self.replay_command:
                raise ValueError("KERNEL_REPLAYED / DEPENDENCIES_VERIFIED requires build_log_digest and replay_command.")

    @property
    def proof_verified(self) -> bool:
        return (
            self.status in {FormalVerificationStatus.KERNEL_REPLAYED, FormalVerificationStatus.DEPENDENCIES_VERIFIED}
            and len(self.outstanding_obligations) == 0
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "theorem_id": self.theorem_id,
            "source_digest": self.source_digest,
            "status": self.status.value,
            "proof_verified": self.proof_verified,
            "toolchain_version": self.toolchain_version,
            "dependency_versions": dict(self.dependency_versions),
            "build_log_digest": self.build_log_digest,
            "replay_command": self.replay_command,
            "admitted_assumptions": list(self.admitted_assumptions),
            "outstanding_obligations": list(self.outstanding_obligations),
            "empirical_model_validated": False,
            "bar_increment": self.bar_increment,
        }


def compute_effective_verification_tiers(
    local_tiers: Mapping[str, FormalVerificationStatus],
    dependencies: Mapping[str, Sequence[str]],
) -> dict[str, FormalVerificationStatus]:
    """ALG-R4-04: T_effective(v) = min(T_local(v), min_{u -> v} T_effective(u)) over dependency DAG."""
    rank_to_status = {r: s for s, r in _FORMAL_RANK.items()}
    memo: dict[str, int] = {}

    def _resolve(node: str, visiting: set[str]) -> int:
        if node in memo:
            return memo[node]
        if node in visiting:
            raise ValueError(f"Cycle detected in verification dependency graph at {node!r}.")
        visiting.add(node)
        local_r = _FORMAL_RANK[local_tiers.get(node, FormalVerificationStatus.UNVERIFIED)]
        dep_ranks = [_resolve(u, visiting) for u in dependencies.get(node, ())]
        visiting.remove(node)
        eff = min([local_r] + dep_ranks)
        memo[node] = eff
        return eff

    return {k: rank_to_status[_resolve(k, set())] for k in local_tiers}


# ---------------------------------------------------------------------------
# EG-824 — Research-note promotion guard
# ---------------------------------------------------------------------------

PRODUCTION_METHOD_ALLOWLIST: frozenset[str] = frozenset({
    "ldsc.h2.snp",
    "ldsc.rg.bivariate",
    "magma.gene.association",
    "magma.geneset.competitive",
    "twas.summary.association",
    "coloc.abf.regional",
    "coloc.hyprcoloc.multitrait",
    "mr.ivw.fixed",
    "mr.ivw.random",
    "mr.egger",
    "mr.weighted_median",
    "cgr.evidence.adjudicate",
})

QUARANTINED_RESEARCH_METHODS: frozenset[str] = frozenset({
    "ldsc.cosine",
    "cosine-ldsc",
    "shield.spectral_cert",
    "shield.edgegate_slalom",
    "shield.spectator_lava",
    "shield.cutcert_plexus",
    "shield.pullback_xpass",
    "shield.transfer_cert",
    "fmap.partial_id",
    "prs.transfer_research",
})


class ResearchPromotionBlockedError(PermissionError):
    """Raised when an experimental/research-note method attempts to enter production dispatch (EG-824)."""


def assert_production_method_allowed(method_id: str, *, allow_experimental: bool = False) -> None:
    """Block quarantined research notes (e.g. Cosine-LDSC) from default production dispatch (EG-824)."""
    norm = str(method_id).strip().lower()
    if allow_experimental:
        return
    if norm in QUARANTINED_RESEARCH_METHODS or norm.startswith(("exp.", "research.", "alg.")):
        raise ResearchPromotionBlockedError(
            f"Method {method_id!r} is quarantined under ADR-005 and blocked from default production dispatch (EG-824)."
        )
    if norm not in PRODUCTION_METHOD_ALLOWLIST:
        raise ResearchPromotionBlockedError(
            f"Method {method_id!r} is not on PRODUCTION_METHOD_ALLOWLIST; explicit experimental registration required (EG-824)."
        )

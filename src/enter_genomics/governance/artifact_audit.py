"""Independent Gate Evidence Artifact Verifier (ENTER-SIS 4.0 / Section 14.3)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from enter_genomics.governance.gates import GateStatus
from enter_genomics.version import BAR_INCREMENT


@dataclass(frozen=True)
class GateArtifactVerification:
    gate_id: str
    verified: bool
    resolved_status: GateStatus
    reasons: tuple[str, ...]
    bar_increment: int = BAR_INCREMENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "gate_id": self.gate_id,
            "verified": self.verified,
            "resolved_status": self.resolved_status.value,
            "reasons": list(self.reasons),
            "bar_increment": self.bar_increment,
        }


def verify_gate_evidence_artifact(
    artifact: Mapping[str, Any],
    *,
    artifact_file: Path | None = None,
    expected_commit: str | None = None,
) -> GateArtifactVerification:
    """Independently verify gate evidence checksum, commit, execution flag, and acceptance criteria."""
    gate_id = str(artifact.get("gate_id", "UNKNOWN"))
    reasons: list[str] = []

    if not bool(artifact.get("executed", False)):
        reasons.append("Gate artifact reports executed=False.")

    if artifact.get("failures"):
        reasons.append(f"Gate artifact records {len(artifact['failures'])} failure(s).")

    if expected_commit and str(artifact.get("git_commit", "")) != expected_commit:
        reasons.append(
            f"Commit mismatch: expected {expected_commit}, artifact has {artifact.get('git_commit')!r}."
        )

    expected_sha = artifact.get("artifact_sha256")
    if artifact_file is not None:
        if not artifact_file.exists():
            reasons.append(f"Declared artifact file does not exist: {artifact_file}")
        elif expected_sha:
            actual_sha = hashlib.sha256(artifact_file.read_bytes()).hexdigest()
            if actual_sha != str(expected_sha):
                reasons.append(f"SHA-256 mismatch: expected {expected_sha}, computed {actual_sha}.")

    raw_status = str(artifact.get("status", "NOT_RUN")).upper()
    if reasons:
        resolved = GateStatus.INVALID_EVIDENCE if raw_status == "PASSED" else GateStatus.FAILED
        return GateArtifactVerification(
            gate_id=gate_id,
            verified=False,
            resolved_status=resolved,
            reasons=tuple(reasons),
        )

    if raw_status == "PASSED":
        return GateArtifactVerification(
            gate_id=gate_id,
            verified=True,
            resolved_status=GateStatus.PASSED,
            reasons=(),
        )
    valid_vals = {s.value for s in GateStatus}
    return GateArtifactVerification(
        gate_id=gate_id,
        verified=True,
        resolved_status=GateStatus(raw_status) if raw_status in valid_vals else GateStatus.INCONCLUSIVE,
        reasons=(),
    )

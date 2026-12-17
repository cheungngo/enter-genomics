"""MR-421: Versioned external reference comparison artifact schema and Gate E evaluator."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ReferenceComparisonArtifact:
    method_id: str
    candidate_version: str
    reference_software: str
    reference_version: str
    candidate_digest: str
    reference_digest: str
    fixture_digest: str
    parameter_digest: str
    n_expected: int
    n_compared: int
    n_missing: int
    n_failed: int
    tolerance_policy: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "method_id": self.method_id,
            "candidate_version": self.candidate_version,
            "reference_software": self.reference_software,
            "reference_version": self.reference_version,
            "candidate_digest": self.candidate_digest,
            "reference_digest": self.reference_digest,
            "fixture_digest": self.fixture_digest,
            "parameter_digest": self.parameter_digest,
            "n_expected": self.n_expected,
            "n_compared": self.n_compared,
            "n_missing": self.n_missing,
            "n_failed": self.n_failed,
            "tolerance_policy": self.tolerance_policy,
        }


def load_reference_artifact(path: str | Path) -> ReferenceComparisonArtifact:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    required = (
        "method_id",
        "candidate_version",
        "reference_software",
        "reference_version",
        "candidate_digest",
        "reference_digest",
        "fixture_digest",
        "parameter_digest",
        "n_expected",
        "n_compared",
        "n_missing",
        "n_failed",
        "tolerance_policy",
    )
    missing = [k for k in required if k not in data]
    if missing:
        raise ValueError(f"Reference artifact missing required fields: {missing}")
    return ReferenceComparisonArtifact(
        method_id=str(data["method_id"]),
        candidate_version=str(data["candidate_version"]),
        reference_software=str(data["reference_software"]),
        reference_version=str(data["reference_version"]),
        candidate_digest=str(data["candidate_digest"]),
        reference_digest=str(data["reference_digest"]),
        fixture_digest=str(data["fixture_digest"]),
        parameter_digest=str(data["parameter_digest"]),
        n_expected=int(data["n_expected"]),
        n_compared=int(data["n_compared"]),
        n_missing=int(data["n_missing"]),
        n_failed=int(data["n_failed"]),
        tolerance_policy=str(data["tolerance_policy"]),
    )


def evaluate_reference_artifact(artifact: ReferenceComparisonArtifact) -> tuple[bool, str]:
    """Recompute Gate E pass/fail strictly from measured artifact fields."""
    if artifact.n_expected <= 0 or artifact.n_compared <= 0:
        return False, "Reference artifact has zero compared fixtures."
    if artifact.n_compared + artifact.n_missing < artifact.n_expected:
        return False, f"Incomplete comparison coverage ({artifact.n_compared}+{artifact.n_missing} < {artifact.n_expected})."
    if artifact.n_failed > 0:
        return False, f"Reference comparison reported {artifact.n_failed} failed fixture(s)."
    return True, (
        f"Reference parity passed for {artifact.method_id} vs "
        f"{artifact.reference_software} {artifact.reference_version} "
        f"({artifact.n_compared}/{artifact.n_expected}, policy={artifact.tolerance_policy})."
    )

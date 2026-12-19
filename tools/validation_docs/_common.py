"""Shared constants, controlled vocabularies, and python -O-safe guards for EG-VALDOC."""

from __future__ import annotations

import hashlib
import json
import re
import tomllib
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
REG_DIR = REPO_ROOT / "registries" / "external_validation"
SCHEMA_DIR = REPO_ROOT / "schemas" / "external_validation"
CATALOG_DIR = REPO_ROOT / "docs" / "catalog"
VAL_DOCS_DIR = REPO_ROOT / "docs" / "validation"

VALIDATION_DIMENSIONS: tuple[str, ...] = ("V1", "V2", "V3", "V4", "V5")

VALIDATION_OUTCOMES: frozenset[str] = frozenset({
    "PASSED",
    "FAILED",
    "INCONCLUSIVE",
    "BLOCKED_DATA",
    "BLOCKED_CAPABILITY",
    "BLOCKED_COMPARATOR",
    "INVALID_EVIDENCE",
    "EXECUTION_ERROR",
    "NOT_STARTED",
    "NOT_APPLICABLE",
})

CLAIM_VERDICTS: frozenset[str] = frozenset({
    "SUPPORTED_WITHIN_SCOPE",
    "PARTIALLY_SUPPORTED",
    "CONTRADICTED",
    "INCONCLUSIVE",
    "NOT_EVALUATED",
    "BLOCKED_DATA",
    "BLOCKED_CAPABILITY",
    "INVALID_EVIDENCE",
    "EXPERIMENTAL_NON_PROMOTABLE",
})

EVIDENCE_HIERARCHY: tuple[tuple[str, str, str], ...] = (
    ("E0", "Contract and schema verification", "Software compliance"),
    ("E1", "Mathematical and numerical verification using empirical matrices", "Computational correctness"),
    ("E2", "Reproduction of published empirical analyses", "Reference consistency"),
    ("E3", "Independent cohort evaluation", "Empirical reproducibility"),
    ("E4", "Orthogonal experimental evidence", "Biological corroboration"),
    ("E5", "Prospective or clinically validated evidence", "Outside this programme"),
)

COMPARATOR_MATURITY: tuple[tuple[str, str], ...] = (
    ("C0", "Comparator identified"),
    ("C1", "Comparator registered"),
    ("C2", "Comparator adapter available"),
    ("C3", "Known-answer verification completed"),
    ("C4", "Comparator executed on empirical data"),
    ("C5", "Comparator independently reproduced"),
)

GOVERNANCE_CLASSES: tuple[tuple[str, str], ...] = (
    ("G0", "Validator self-test"),
    ("G1", "Target component tested"),
    ("G2", "Target integration tested"),
    ("G3", "End-to-end target enforcement tested"),
    ("G4", "Independently reproduced governance enforcement"),
)

SNAPSHOT_STATES: frozenset[str] = frozenset({
    "CURRENT",
    "HISTORICAL",
    "STALE",
    "SUPERSEDED",
    "TARGET_REVISION_UNVERIFIED",
})

EXECUTION_PROFILES: tuple[str, ...] = (
    "unit", "contract", "governance", "smoke",
    "reference", "empirical", "locked", "reproduction",
)

EMPIRICAL_PROFILES: frozenset[str] = frozenset({"empirical", "locked", "reproduction"})

PERFORMANCE_AUDIT_LEVELS: tuple[tuple[str, str], ...] = (
    ("LEVEL_A_PUBLISHED_RETRIEVED", "Published performance retrieved"),
    ("LEVEL_B_PUBLISHED_CHECKED", "Published performance checked"),
    ("LEVEL_C_INDEPENDENTLY_REPRODUCED", "Performance independently reproduced"),
    ("LEVEL_D_EXTERNALLY_EVALUATED", "Performance externally evaluated"),
)

PROHIBITED_BADGE_PHRASES: tuple[str, ...] = (
    "scientifically validated",
    "100% validated",
    "20/20 studies passed",
    "all engines validated",
    "clinically validated",
    "causally verified",
    "independent replication complete",
)

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
GIT_SHA_RE = re.compile(r"^[0-9a-f]{40}$")


class ValidationDocGuardError(RuntimeError):
    """Explicit runtime guard error that remains active under python -O."""


def require(condition: bool, message: str) -> None:
    """Enforce an invariant with an explicit exception (never bare assert)."""
    if not condition:
        raise ValidationDocGuardError(message)


def load_toml(path: Path) -> dict[str, Any]:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json_deterministic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def validate_outcome_transition(source_outcome: str, reported_outcome: str) -> None:
    """VALDOC-INV-004 / INV-005 / INV-019: Prevent illegal outcome coercion."""
    require(source_outcome in VALIDATION_OUTCOMES, f"Unknown source outcome: {source_outcome}")
    require(reported_outcome in VALIDATION_OUTCOMES, f"Unknown reported outcome: {reported_outcome}")
    if source_outcome in {"BLOCKED_DATA", "BLOCKED_CAPABILITY", "BLOCKED_COMPARATOR", "INVALID_EVIDENCE", "EXECUTION_ERROR"}:
        require(
            reported_outcome != "PASSED",
            f"VALDOC-INV-004 violation: cannot convert {source_outcome} into PASSED.",
        )
    if source_outcome == "INCONCLUSIVE":
        require(
            reported_outcome not in {"PASSED", "FAILED"},
            "VALDOC-INV-005 violation: INCONCLUSIVE must remain distinct from PASSED/FAILED.",
        )
    if source_outcome == "NOT_STARTED":
        require(
            reported_outcome != "BLOCKED_DATA",
            "NOT_STARTED must remain distinct from BLOCKED_DATA.",
        )


def validate_empirical_claim(profile: str, is_preflight_only: bool, claims_empirical_pass: bool) -> None:
    """VALDOC-INV-003 / INV-018: Reference/governance fixtures and empirical preflights cannot pass empirical checks."""
    require(profile in EXECUTION_PROFILES, f"Unknown execution profile: {profile}")
    if claims_empirical_pass:
        require(
            profile in EMPIRICAL_PROFILES,
            f"VALDOC-INV-003 violation: non-empirical profile {profile!r} cannot establish empirical pass.",
        )
        require(
            not is_preflight_only,
            "VALDOC-INV-018 violation: empirical preflight artifact cannot satisfy empirical completion.",
        )


def validate_governance_claim(evidence_class: str, claims_target_enforcement: bool) -> None:
    """VALDOC-INV-010: G0 validator self-tests cannot be reported as target enforcement."""
    valid_classes = {c for c, _ in GOVERNANCE_CLASSES}
    require(evidence_class in valid_classes, f"Unknown governance evidence class: {evidence_class}")
    if claims_target_enforcement:
        require(
            evidence_class != "G0",
            "VALDOC-INV-010 violation: G0 validator self-test cannot support target enforcement claims.",
        )


def validate_pgs_audit_claim(audit_level: str, claims_reproduction: bool) -> None:
    """VD-019: LEVEL_A published retrieval cannot be reported as independent reproduction."""
    valid_levels = {lvl for lvl, _ in PERFORMANCE_AUDIT_LEVELS}
    require(audit_level in valid_levels, f"Unknown performance audit level: {audit_level}")
    if claims_reproduction:
        require(
            audit_level in {"LEVEL_C_INDEPENDENTLY_REPRODUCED", "LEVEL_D_EXTERNALLY_EVALUATED"},
            f"VD-019 violation: {audit_level} cannot support independent reproduction claims.",
        )


def compute_selective_metrics(n_eligible: int, n_decisive: int, n_incorrect_decisive: int) -> dict[str, Any]:
    """Return coverage and selective risk, preserving missingness when denominators are zero."""
    coverage: float | None = (n_decisive / n_eligible) if n_eligible > 0 else None
    selective_risk: float | None = (n_incorrect_decisive / n_decisive) if n_decisive > 0 else None
    return {
        "n_eligible": n_eligible,
        "n_decisive": n_decisive,
        "n_incorrect_decisive": n_incorrect_decisive,
        "coverage": coverage,
        "selective_risk": selective_risk,
        "coverage_status": "OBSERVED" if coverage is not None else "MISSING_ZERO_DENOMINATOR",
        "selective_risk_status": "OBSERVED" if selective_risk is not None else "MISSING_ZERO_DENOMINATOR",
    }

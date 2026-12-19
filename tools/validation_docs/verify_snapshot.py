"""Verify pinned ENTER-VALIDATE snapshot lock, provenance, digests, and invariants."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (
    CLAIM_VERDICTS,
    GIT_SHA_RE,
    REG_DIR,
    SHA256_RE,
    SNAPSHOT_STATES,
    VALIDATION_OUTCOMES,
    ValidationDocGuardError,
    load_json,
    load_toml,
    require,
)


def verify_snapshot_dict(
    snapshot: dict[str, Any],
    sources: dict[str, Any],
    *,
    expected_target_version: str | None = None,
    invalidated_digests: set[str] | None = None,
) -> list[str]:
    """Validate a snapshot dict; raises ValidationDocGuardError on invariant breach."""
    warnings: list[str] = []

    require(snapshot.get("bar_increment") == 0, "VALDOC-INV-017: bar_increment must be 0.")
    require(sources.get("policy", {}).get("bar_increment") == 0, "VALDOC-INV-017: sources.toml bar_increment must be 0.")
    require(
        sources.get("policy", {}).get("allow_blanket_engine_pass") is False,
        "VALDOC-INV-006: allow_blanket_engine_pass must be false.",
    )
    require(
        sources.get("policy", {}).get("allow_automatic_experimental_promotion") is False,
        "VALDOC-INV-012: allow_automatic_experimental_promotion must be false.",
    )

    status = snapshot.get("snapshot_status")
    require(status in SNAPSHOT_STATES, f"Invalid snapshot_status: {status!r}")

    validator = snapshot.get("validator", {})
    v_commit = validator.get("commit")
    require(
        isinstance(v_commit, str) and bool(GIT_SHA_RE.match(v_commit)),
        f"VD-003: validator.commit must be a 40-char hex Git SHA, got {v_commit!r}",
    )

    target = snapshot.get("target", {})
    t_commit = target.get("commit")
    t_verified = bool(target.get("revision_verified"))
    if status == "CURRENT":
        require(
            isinstance(t_commit, str) and bool(GIT_SHA_RE.match(t_commit)) and t_verified,
            "VD-002 / VALDOC-INV-002: CURRENT snapshot requires a verified 40-char target.commit.",
        )
        require(
            t_commit != v_commit,
            "VALDOC-INV-002: target.commit must be independently verified and distinct from validator.commit.",
        )
    elif not t_commit or not t_verified:
        warnings.append("TARGET_REVISION_UNVERIFIED: target.commit is absent or unverified.")

    if expected_target_version and target.get("version") != expected_target_version:
        raise ValidationDocGuardError(
            f"VD-006: Target-version mismatch (snapshot={target.get('version')!r} vs expected={expected_target_version!r})."
        )

    proto = snapshot.get("protocol", {})
    pinned = sources.get("pinned_digests", {})
    for key, src_key in [
        ("digest", "protocols_toml"),
        ("threshold_digest", "thresholds_toml"),
        ("preregistration_digest", "preregistration_lock_json"),
    ]:
        val = proto.get(key)
        require(isinstance(val, str) and bool(SHA256_RE.match(val)), f"VD-005: Invalid SHA-256 for protocol.{key}")
        if src_key in pinned:
            require(val == pinned[src_key], f"VD-005: Protocol digest mismatch for {key}: {val} != {pinned[src_key]}")

    rep_digest = snapshot.get("evidence", {}).get("report_digest")
    require(isinstance(rep_digest, str) and bool(SHA256_RE.match(rep_digest)), "VD-004: Invalid evidence.report_digest")
    if "historical_pilot_report_json" in pinned:
        require(
            rep_digest == pinned["historical_pilot_report_json"],
            f"VD-004: Report checksum mismatch: {rep_digest} != {pinned['historical_pilot_report_json']}",
        )

    if invalidated_digests:
        referenced = {val for val in proto.values() if isinstance(val, str)}
        if rep_digest:
            referenced.add(rep_digest)
        hit = referenced & invalidated_digests
        if hit:
            raise ValidationDocGuardError(f"VD-008: Snapshot invalidated by upstream digest(s): {sorted(hit)}")

    studies = snapshot.get("studies", [])
    require(len(studies) == 20, f"VD-025: Expected 20 principal studies, found {len(studies)}")
    gates = snapshot.get("gates", [])
    require(len(gates) == 16, f"VD-027: Expected 16 validation gates, found {len(gates)}")
    for g in gates:
        require(g.get("historical_pilot_0_1_0_status") in VALIDATION_OUTCOMES, f"Invalid historical gate status: {g}")
        require(g.get("current_verified_status") in VALIDATION_OUTCOMES, f"Invalid current gate status: {g}")
        if g.get("current_verified_status") == "NOT_APPLICABLE":
            require(bool(g.get("inapplicability_justification")), f"VD-015: NOT_APPLICABLE gate {g.get('gate_id')} needs justification.")

    gov = snapshot.get("governance_challenges", [])
    require(len(gov) == 36, f"Expected 36 ENTER-VALIDATE 2.0 governance challenges, found {len(gov)}")

    neg = snapshot.get("negative_and_unresolved_findings", [])
    require(len(neg) >= 1, "VALDOC-INV-011: negative_and_unresolved_findings must never be empty.")

    pilot = snapshot.get("historical_pilot_0_1_0", {})
    require(pilot.get("programme_version") == "0.1.0", "VD-032: historical_pilot_0_1_0 must be preserved.")
    require(pilot.get("applicability_to_v2") == "HISTORICAL_ONLY", "VD-032: historical pilot must stay HISTORICAL_ONLY.")
    require(pilot.get("bar_increment") == 0, "VALDOC-INV-017: historical pilot bar_increment must be 0.")

    for cl in snapshot.get("scientific_claims", []):
        v = cl.get("verdict")
        if v is not None:
            require(v in CLAIM_VERDICTS, f"VD-030: Unknown claim verdict {v!r}")

    return warnings


def main() -> int:
    sources = load_toml(REG_DIR / "sources.toml")
    snapshot = load_json(REG_DIR / "snapshots.lock.json")
    target_ver = sources.get("programme", {}).get("target_version")
    warnings = verify_snapshot_dict(snapshot, sources, expected_target_version=target_ver)
    print(f"verify_snapshot: OK (snapshot_id={snapshot['snapshot_id']}, status={snapshot['snapshot_status']}, warnings={len(warnings)})")
    for w in warnings:
        print("  NOTE:", w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

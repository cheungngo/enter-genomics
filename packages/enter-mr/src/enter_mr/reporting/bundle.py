"""Section 29.1 & MR-409: Versioned reproducible study bundle writer and 3-tier verifier (J1/J2/J3)."""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any

import numpy as np
import scipy

REQUIRED_BUNDLE_FILES: tuple[str, ...] = (
    "manifest.frozen.json",
    "environment.json",
    "software_versions.json",
    "input_certificates.json",
    "harmonization.json",
    "selection_history.json",
    "instrument_summary.json",
    "sample_overlap.json",
    "covariance.json",
    "identification.json",
    "assumptions.json",
    "estimands.json",
    "estimator_results.json",
    "confidence_sets.json",
    "sensitivity.json",
    "multiplicity.json",
    "evidence_graph.json",
    "execution_witnesses.json",
    "reference_validation.json",
    "unresolved_obligations.json",
    "claims.json",
    "strobe_mr.json",
    "report.html",
    "checksums.sha256",
)

V2_EXTRA_BUNDLE_FILES: tuple[str, ...] = (
    "execution_plan.json",
    "closure_ledger.json",
    "bundle_manifest.json",
)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def write_study_bundle(
    out_dir: str | Path,
    payloads: dict[str, Any],
    report_html: str,
    *,
    enter_mr_version: str = "1.0.0",
) -> Path:
    """Write all required study bundle files plus v2 extensions and exact SHA-256 checksums (MR-409)."""
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)

    defaults: dict[str, Any] = {
        "environment.json": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
        },
        "software_versions.json": {
            "enter_mr": enter_mr_version,
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
    }

    all_files = [f for f in REQUIRED_BUNDLE_FILES if f != "checksums.sha256"]
    for extra in V2_EXTRA_BUNDLE_FILES:
        if extra == "bundle_manifest.json" or extra in payloads:
            all_files.append(extra)

    written: list[str] = []
    for fname in all_files:
        fpath = target / fname
        if fname == "report.html":
            fpath.write_text(report_html, encoding="utf-8")
        elif fname == "bundle_manifest.json":
            bm = {
                "bundle_schema_version": "2.0",
                "enter_mr_version": enter_mr_version,
                "expected_files": sorted(all_files),
            }
            fpath.write_text(json.dumps(bm, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        else:
            obj = payloads.get(fname, defaults.get(fname, {}))
            fpath.write_text(
                json.dumps(obj, indent=2, sort_keys=True, default=str) + "\n",
                encoding="utf-8",
            )
        written.append(fname)

    lines = [f"{_sha256_file(target / fn)}  {fn}" for fn in sorted(written)]
    (target / "checksums.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def verify_study_bundle(bundle_dir: str | Path, *, check_scientific: bool = True) -> tuple[bool, list[str]]:
    """MR-409: Three-tier bundle verification (J1 Structural, J2 Exact Checksum Coverage, J3 Scientific)."""
    target = Path(bundle_dir)
    errors: list[str] = []

    # J1: Structural completeness
    for fname in REQUIRED_BUNDLE_FILES:
        if not (target / fname).exists():
            errors.append(f"J1 missing required bundle file: {fname}")

    expected_payloads = {f for f in REQUIRED_BUNDLE_FILES if f != "checksums.sha256"}
    bm_path = target / "bundle_manifest.json"
    if bm_path.exists():
        try:
            bm = json.loads(bm_path.read_text(encoding="utf-8"))
            for fn in bm.get("expected_files", ()):
                expected_payloads.add(str(fn))
                if not (target / fn).exists():
                    errors.append(f"J1 missing v2 declared bundle file: {fn}")
        except (ValueError, KeyError) as exc:
            errors.append(f"J1 malformed bundle_manifest.json: {exc}")

    # J2: Exact checksum coverage (expected_payloads == checksummed_payloads, no duplicates, non-empty)
    checksum_file = target / "checksums.sha256"
    if checksum_file.exists():
        seen: dict[str, str] = {}
        raw_lines = [ln for ln in checksum_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if not raw_lines:
            errors.append("J2 checksums.sha256 is empty.")
        for raw in raw_lines:
            expected_digest, sep, fn = raw.partition("  ")
            fn = fn.strip()
            if not sep or not fn:
                errors.append(f"J2 malformed checksum line: {raw!r}")
                continue
            if fn in seen:
                errors.append(f"J2 duplicate checksum entry: {fn}")
                continue
            seen[fn] = expected_digest
            fpath = target / fn
            if not fpath.exists():
                errors.append(f"J2 checksummed file missing: {fn}")
            else:
                actual = _sha256_file(fpath)
                if actual != expected_digest:
                    errors.append(f"J2 checksum mismatch for {fn}: expected {expected_digest}, got {actual}")

        missing_from_checksums = sorted(expected_payloads - set(seen.keys()))
        for fn in missing_from_checksums:
            errors.append(f"J2 expected payload missing from checksums.sha256: {fn}")

        on_disk = {p.name for p in target.iterdir() if p.is_file() and p.name != "checksums.sha256"}
        unlisted_on_disk = sorted(on_disk - set(seen.keys()))
        for fn in unlisted_on_disk:
            errors.append(f"J2 unlisted extra file in bundle directory: {fn}")

    # J3: Scientific completeness
    if check_scientific and not errors:
        try:
            est_res = json.loads((target / "estimator_results.json").read_text(encoding="utf-8"))
            witnesses = json.loads((target / "execution_witnesses.json").read_text(encoding="utf-8"))
            cov = json.loads((target / "covariance.json").read_text(encoding="utf-8"))
            if isinstance(est_res, dict) and len(est_res) > 0:
                if not isinstance(witnesses, list) or len(witnesses) < len(est_res):
                    errors.append(
                        f"J3 incomplete execution witnesses: {len(witnesses) if isinstance(witnesses, list) else 0} < {len(est_res)} estimators."
                    )
            if isinstance(cov, dict) and cov and "provenance" not in cov:
                errors.append("J3 covariance.json missing provenance field.")
        except (ValueError, OSError) as exc:
            errors.append(f"J3 JSON read error during scientific verification: {exc}")

    return (len(errors) == 0), errors


def load_bundle_provenance(bundle_dir: str | Path) -> dict[str, Any]:
    """Rehydrate frozen manifest, estimand, and claims for inspection (MR-410)."""
    target = Path(bundle_dir)
    return {
        "manifest": json.loads((target / "manifest.frozen.json").read_text(encoding="utf-8")),
        "estimands": json.loads((target / "estimands.json").read_text(encoding="utf-8")),
        "claims": json.loads((target / "claims.json").read_text(encoding="utf-8")),
        "identification": json.loads((target / "identification.json").read_text(encoding="utf-8")),
    }

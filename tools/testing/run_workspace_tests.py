"""Unified workspace-wide test discovery and reporting across platform + all 9 packages (EG-907)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]


def discover_test_suites(repo_root: Path = REPO_ROOT) -> list[dict[str, Any]]:
    """Programmatically discover platform and package-local test suites (EG-907)."""
    suites: list[dict[str, Any]] = []
    root_tests = repo_root / "tests"
    suites.append({
        "suite_id": "platform",
        "path": str(root_tests.relative_to(repo_root)),
        "exists": root_tests.is_dir(),
        "test_files": sorted(p.relative_to(repo_root).as_posix() for p in root_tests.rglob("test_*.py")) if root_tests.is_dir() else [],
    })
    pkgs_dir = repo_root / "packages"
    if pkgs_dir.is_dir():
        for pkg in sorted(p for p in pkgs_dir.iterdir() if p.is_dir()):
            tdir = pkg / "tests"
            suites.append({
                "suite_id": pkg.name,
                "path": str(tdir.relative_to(repo_root)),
                "exists": tdir.is_dir(),
                "test_files": sorted(p.relative_to(repo_root).as_posix() for p in tdir.rglob("test_*.py")) if tdir.is_dir() else [],
            })
    return suites


def build_workspace_pythonpath(repo_root: Path = REPO_ROOT) -> str:
    paths = [
        repo_root / "src",
        repo_root / "packages" / "enter-core" / "src",
        repo_root / "packages" / "enter-ldsc",
        repo_root / "packages" / "enter-magma" / "src",
        repo_root / "packages" / "enter-twas",
        repo_root / "packages" / "enter-coloc" / "src",
        repo_root / "packages" / "enter-mr" / "src",
        repo_root / "packages" / "cgr-enter",
        repo_root / "packages" / "enter-fmap" / "src",
        repo_root / "packages" / "enter-prs" / "src",
        repo_root / "packages" / "enter-cell" / "src",
        repo_root / "packages" / "enter-spatial" / "src",
    ]
    pkgs_dir = repo_root / "packages"
    if pkgs_dir.is_dir():
        for pkg in sorted(p for p in pkgs_dir.iterdir() if p.is_dir()):
            cand = pkg / "src" if (pkg / "src").is_dir() else pkg
            if cand not in paths:
                paths.append(cand)
    existing = [str(p) for p in paths if p.exists()]
    prior = os.environ.get("PYTHONPATH", "")
    return os.pathsep.join(existing + ([prior] if prior else []))


def run_workspace_inventory(repo_root: Path = REPO_ROOT, *, execute: bool = False) -> dict[str, Any]:
    suites = discover_test_suites(repo_root)
    missing_suites = [s["suite_id"] for s in suites if not s["exists"] or not s["test_files"]]
    results: list[dict[str, Any]] = []
    if execute:
        env = os.environ.copy()
        env["PYTHONPATH"] = build_workspace_pythonpath(repo_root)
        for s in suites:
            if not s["exists"] or not s["test_files"]:
                results.append({"suite_id": s["suite_id"], "status": "MISSING_OR_EMPTY", "returncode": None})
                continue
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", str(repo_root / s["path"])],
                cwd=str(repo_root),
                env=env,
                capture_output=True,
                text=True,
            )
            results.append({
                "suite_id": s["suite_id"],
                "status": "PASSED" if proc.returncode == 0 else "FAILED",
                "returncode": proc.returncode,
                "summary": (proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""),
            })
    return {
        "total_suites_discovered": len(suites),
        "suites_with_tests": len(suites) - len(missing_suites),
        "missing_or_empty_suites": missing_suites,
        "suites": suites,
        "execution_results": results,
    }


def main(argv: list[str] | None = None) -> int:
    execute = "--run" in (argv if argv is not None else sys.argv[1:])
    report = run_workspace_inventory(execute=execute)
    print(json.dumps(report, indent=2, sort_keys=True))
    if execute and any(r["status"] == "FAILED" for r in report["execution_results"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Migration integrity and backward compatibility tests (EG-001, EG-005, EG-009, Gates A/B/C/G)."""

from __future__ import annotations

import importlib
import json
from pathlib import Path

from enter_genomics.capabilities import discover_capabilities
from enter_genomics.contracts.results import ImplementationAvailability
from enter_genomics.governance import GateStatus, evaluate_platform_gates
from enter_genomics.registry import find_repo_root, verify_registries

EXPECTED_PACKAGES = [
    ("enter-core", "enter_core"),
    ("enter-ldsc", "enter_ldsc"),
    ("enter-magma", "enter_magma"),
    ("enter-twas", "enter_twas"),
    ("enter-coloc", "enter_coloc"),
    ("enter-mr", "enter_mr"),
    ("cgr-enter", "cgr_enter"),
]


def test_all_seven_packages_and_source_manifests_present() -> None:
    root = find_repo_root()
    for pkg, _ in EXPECTED_PACKAGES:
        assert (root / "packages" / pkg / "pyproject.toml").exists()
        manifest_path = root / "migration" / "baseline" / "source_manifests" / f"{pkg}.json"
        assert manifest_path.exists()
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert data["package"] == pkg
        assert data["file_count"] > 0
        assert len(data["tree_sha256"]) == 64


def test_legacy_python_namespaces_preserved() -> None:
    for _, mod_name in EXPECTED_PACKAGES:
        mod = importlib.import_module(mod_name)
        assert mod is not None
    caps = discover_capabilities()
    for pkg, _ in EXPECTED_PACKAGES:
        assert caps[pkg].availability == ImplementationAvailability.AVAILABLE


def test_registries_and_gates_a_b_c_g_pass() -> None:
    reg = verify_registries()
    assert reg["ok"] is True
    gates = evaluate_platform_gates(profile="integrated")
    by_id = {g["gate_id"]: g["status"] for g in gates["gates"]}
    for gid in ("A", "B", "C", "G"):
        assert by_id[gid] == GateStatus.PASSED.value
    # Unexecuted gates must report NOT_RUN honestly (never hardcoded PASSED)
    assert by_id["I"] == GateStatus.NOT_RUN.value
    assert gates["bar_increment"] == 0

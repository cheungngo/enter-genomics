"""Generate deterministic machine-readable catalogs in docs/catalog/."""

from __future__ import annotations

import importlib
import inspect
import json
from pathlib import Path
from typing import Any

from _common import (
    PACKAGE_SPECS,
    REPO_ROOT,
    classify_symbol,
    ensure_workspace_sys_path,
    load_toml,
    parse_frontmatter,
    safe_signature,
    write_json,
)

CATALOG_DIR = REPO_ROOT / "docs" / "catalog"


def build_repository_catalog(pyproject: dict[str, Any], compat: dict[str, Any]) -> dict[str, Any]:
    proj = pyproject["project"]
    return {
        "catalog_schema_version": "1.0.0",
        "repository": {
            "owner": "cheungngo",
            "name": "enter-genomics",
            "project_name": "ENTER-Genomics",
            "documented_version": proj["version"],
            "repository_type": "monorepo",
            "primary_language": "Python",
            "requires_python": proj["requires-python"],
            "interface_architecture": compat["platform"]["scientific_interface_target"],
            "primary_namespace": "enter_genomics",
            "cli_executable": "enter-genomics",
            "license": proj["license"],
        },
        "inventory": {
            "scientific_engine_count": len(PACKAGE_SPECS),
            "platform_path": "src/enter_genomics",
            "packages_path": "packages",
            "registry_path": "registries",
            "tests_path": "tests",
            "documentation_path": "docs",
            "schemas_path": "schemas",
            "compatibility_metadata": "compatibility.toml",
            "build_metadata": "pyproject.toml",
        },
        "engines": [p["id"] for p in PACKAGE_SPECS],
        "verification": {
            "metadata_source": "pyproject.toml + compatibility.toml",
            "source_revision": None,
            "runtime_verification": "tested_in_workspace",
            "scientific_validation": "not_independently_validated",
        },
    }


def build_packages_catalog(compat: dict[str, Any]) -> dict[str, Any]:
    entries = []
    for spec in PACKAGE_SPECS:
        comp = compat["components"][spec["dist"]]
        mod = importlib.import_module(spec["namespace"])
        installed_ver = getattr(mod, "__version__", None)
        entries.append({
            "id": spec["id"],
            "display_name": spec["display_name"],
            "distribution_name": spec["dist"],
            "namespace": spec["namespace"],
            "version": comp["imported_version"],
            "installed_version": installed_ver,
            "target_coordinated_version": comp["target_coordinated_version"],
            "legacy_sis": comp["legacy_sis"],
            "path": spec["path"],
            "component_type": spec["type"],
            "domain": spec["domain"],
            "readme": f"{spec['path']}/README.md",
        })
    return {"schema_version": "1.0.0", "packages": entries}


def build_modules_catalog() -> dict[str, Any]:
    modules: list[dict[str, str]] = []
    for p in sorted((REPO_ROOT / "src" / "enter_genomics").rglob("*.py")):
        rel = p.relative_to(REPO_ROOT / "src").with_suffix("")
        parts = list(rel.parts)
        if parts[-1] == "__init__":
            parts = parts[:-1]
        mod_name = ".".join(parts)
        modules.append({
            "module": mod_name,
            "package": "enter-genomics",
            "path": p.relative_to(REPO_ROOT).as_posix(),
        })
    return {"schema_version": "1.0.0", "platform_modules": modules}


def build_public_api_catalog() -> dict[str, Any]:
    namespaces = [("enter-genomics", "enter_genomics")] + [(p["dist"], p["namespace"]) for p in PACKAGE_SPECS]
    records: list[dict[str, Any]] = []
    for dist, ns in namespaces:
        mod = importlib.import_module(ns)
        exports = sorted(getattr(mod, "__all__", [k for k in dir(mod) if not k.startswith("_")]))
        for sym in exports:
            obj = getattr(mod, sym, None)
            src_path: str | None = None
            try:
                sf = inspect.getsourcefile(obj)
                if sf:
                    sp = Path(sf).resolve()
                    if REPO_ROOT in sp.parents:
                        src_path = sp.relative_to(REPO_ROOT).as_posix()
            except TypeError:
                pass
            records.append({
                "qualified_name": f"{ns}.{sym}",
                "symbol": sym,
                "kind": classify_symbol(obj),
                "public_status": "public",
                "package": dist,
                "namespace": ns,
                "signature": safe_signature(obj) if callable(obj) else None,
                "source": src_path,
            })
    return {"schema_version": "1.0.0", "symbol_count": len(records), "symbols": records}


def build_cli_catalog() -> dict[str, Any]:
    from enter_genomics.cli.main import build_parser

    parser = build_parser()
    commands: list[dict[str, Any]] = []
    for action in parser._actions:
        if hasattr(action, "choices") and isinstance(action.choices, dict):
            for cmd, subp in action.choices.items():
                args_list = []
                for a in subp._actions:
                    if a.dest == "help":
                        continue
                    args_list.append({
                        "dest": a.dest,
                        "option_strings": list(a.option_strings),
                        "required": bool(getattr(a, "required", not bool(a.option_strings))),
                        "default": a.default if isinstance(a.default, (str, int, float, bool, type(None))) else str(a.default),
                        "choices": list(a.choices) if a.choices is not None else None,
                        "help": a.help or "",
                    })
                commands.append({
                    "command_id": f"CLI-{cmd.upper().replace('-', '_')}",
                    "name": cmd,
                    "syntax": f"enter-genomics {cmd}",
                    "description": subp.description or "",
                    "arguments": args_list,
                    "source": "src/enter_genomics/cli/main.py",
                })
    return {"schema_version": "1.0.0", "executable": "enter-genomics", "commands": commands}


def build_capabilities_catalog() -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "capabilities": [
            {
                "id": "CAP-PLATFORM-001",
                "name": "Unified Python namespace and lazy engine facades",
                "owner": "ENTER-Genomics",
                "documented": True,
                "implementation_status": "IMPLEMENTED",
                "test_status": "TESTED",
                "validation_status": "not_applicable",
                "experimental": False,
                "documentation_refs": ["README.md", "docs/reference/python-api.md"],
                "source_refs": ["src/enter_genomics/__init__.py", "src/enter_genomics/api/facades.py"],
                "test_refs": ["tests/migration/test_migration_integrity.py"],
                "limitations": ["Optional domain engines raise CapabilityUnavailableError if not installed."],
            },
            {
                "id": "CAP-PLATFORM-002",
                "name": "Seven-package monorepo workspace preserving legacy namespaces",
                "owner": "ENTER-Genomics",
                "documented": True,
                "implementation_status": "IMPLEMENTED",
                "test_status": "TESTED",
                "validation_status": "not_applicable",
                "experimental": False,
                "documentation_refs": ["README.md", "docs/architecture/compatibility.md"],
                "source_refs": ["pyproject.toml", "compatibility.toml"],
                "test_refs": ["tests/migration/test_migration_integrity.py"],
                "limitations": ["Upstream git histories require running tools/migration/import_git_histories.sh."],
            },
            {
                "id": "CAP-PLATFORM-003",
                "name": "Synthetic end-to-end study demonstration",
                "owner": "ENTER-Genomics",
                "documented": True,
                "implementation_status": "IMPLEMENTED",
                "test_status": "TESTED",
                "validation_status": "not_empirical",
                "experimental": False,
                "documentation_refs": ["README.md", "docs/getting-started/synthetic-demo.md"],
                "source_refs": ["studies/synthetic_end_to_end/study.json", "src/enter_genomics/workflow/engine.py"],
                "test_refs": ["tests/workflow/test_end_to_end_study_and_cli.py"],
                "limitations": ["Synthetic execution does not establish empirical evidence or scientific validation."],
            },
            {
                "id": "CAP-PLATFORM-004",
                "name": "Study Manifest v1 validation and frozen execution planning",
                "owner": "ENTER-Genomics",
                "documented": True,
                "implementation_status": "IMPLEMENTED",
                "test_status": "TESTED",
                "validation_status": "not_applicable",
                "experimental": False,
                "documentation_refs": ["docs/reference/manifests.md", "docs/architecture/execution-lifecycle.md"],
                "source_refs": ["src/enter_genomics/workflow/manifest.py"],
                "test_refs": ["tests/workflow/test_end_to_end_study_and_cli.py", "tests/metamorphic/test_platform_metamorphic.py"],
                "limitations": ["YAML manifests require optional PyYAML dependency."],
            },
            {
                "id": "CAP-PLATFORM-005",
                "name": "Seven-ledger governance and Platform Gates A-P",
                "owner": "ENTER-Genomics",
                "documented": True,
                "implementation_status": "IMPLEMENTED",
                "test_status": "TESTED",
                "validation_status": "requires_review",
                "experimental": False,
                "documentation_refs": ["docs/governance/seven-ledgers.md", "docs/governance/release-gates.md"],
                "source_refs": ["src/enter_genomics/evidence/ledgers.py", "src/enter_genomics/governance/gates.py"],
                "test_refs": ["tests/contracts/test_sis3_contracts.py", "tests/metamorphic/test_platform_metamorphic.py"],
                "limitations": ["Gates without supplied empirical evidence report NOT_RUN or INCONCLUSIVE rather than PASSED."],
            },
            {
                "id": "CAP-PLATFORM-006",
                "name": "Offline 24-section Scientific Companion reporting",
                "owner": "ENTER-Genomics",
                "documented": True,
                "implementation_status": "IMPLEMENTED",
                "test_status": "TESTED",
                "validation_status": "not_applicable",
                "experimental": False,
                "documentation_refs": ["README.md", "docs/reproducibility/bundle-layout.md"],
                "source_refs": ["src/enter_genomics/companion/companion.py"],
                "test_refs": ["tests/workflow/test_end_to_end_study_and_cli.py"],
                "limitations": ["Reporting presents recorded artifacts without establishing clinical or causal conclusions."],
            },
            {
                "id": "CAP-PLATFORM-007",
                "name": "Study 103E consolidated benchmark profile",
                "owner": "ENTER-Genomics",
                "documented": True,
                "implementation_status": "PARTIAL",
                "test_status": "TESTED",
                "validation_status": "unknown",
                "experimental": False,
                "documentation_refs": ["benchmarks/studies/103e/README.md"],
                "source_refs": ["src/enter_genomics/validation/study_103e.py"],
                "test_refs": ["tests/workflow/test_end_to_end_study_and_cli.py"],
                "limitations": ["Benchmark asset discovery is implemented; full empirical benchmark execution requires external datasets."],
            },
            {
                "id": "CAP-PLATFORM-008",
                "name": "Empirical multi-engine orchestration on external cohorts",
                "owner": "ENTER-Genomics",
                "documented": True,
                "implementation_status": "PARTIAL",
                "test_status": "UNKNOWN",
                "validation_status": "unknown",
                "experimental": False,
                "documentation_refs": ["docs/implementation-status.md", "docs/known-limitations.md"],
                "source_refs": ["src/enter_genomics/workflow/engine.py"],
                "test_refs": ["tests/metamorphic/test_platform_metamorphic.py"],
                "limitations": ["Empirical runs fail closed if declared dataset files are absent; external cohort runs are not included in CI."],
            },
        ],
    }


def build_contracts_catalog() -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "interface_architecture": "ENTER-SIS 3.0",
        "contracts": [
            {"id": "SIS-301", "name": "Typed Missingness Algebra (Lifted / MissingWitness / MissingReason)", "source": "src/enter_genomics/contracts/missingness.py"},
            {"id": "SIS-302", "name": "Canonical Variant & VariantUniverse Harmonization", "source": "src/enter_genomics/contracts/variants.py"},
            {"id": "SIS-303", "name": "MatrixCertificate & Signed LD Matrix Semantics", "source": "src/enter_genomics/contracts/variants.py"},
            {"id": "SIS-306", "name": "ScientificResultV3 Immutable Result Envelope", "source": "src/enter_genomics/contracts/results.py"},
            {"id": "SIS-307", "name": "Explicit Observation, Identification, and Validation States", "source": "src/enter_genomics/contracts/results.py"},
            {"id": "SIS-308", "name": "Typed Cross-Engine Exchange Records", "source": "src/enter_genomics/contracts/exchanges.py"},
        ],
    }


def build_invariants_catalog() -> dict[str, Any]:
    invariants = [
        {"id": "INV-001", "statement": "BAR_INCREMENT = 0", "meaning": "Standing zero-bar-increment epistemic invariant across platform and all seven engines.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/version.py", "src/enter_genomics/governance/policy.py"], "test_refs": ["tests/contracts/test_sis3_contracts.py"]},
        {"id": "INV-002", "statement": "MISS != 0.0", "meaning": "No silent zero imputation; missing quantities carry a MissingWitness and raise on float/int/bool coercion.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/contracts/missingness.py"], "test_refs": ["tests/contracts/test_sis3_contracts.py"]},
        {"id": "INV-003", "statement": "No silent synthetic substitution", "meaning": "Empirical manifests with missing dataset paths fail validation instead of substituting synthetic data.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/workflow/manifest.py"], "test_refs": ["tests/metamorphic/test_platform_metamorphic.py"]},
        {"id": "INV-004", "statement": "No unrecorded computational fallback", "meaning": "Computational alternatives and approximations must be recorded explicitly in provenance and result metadata.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/contracts/results.py", "src/enter_genomics/workflow/manifest.py"], "test_refs": ["tests/metamorphic/test_platform_metamorphic.py"]},
        {"id": "INV-005", "statement": "No unsupported method identity", "meaning": "Method implementations must be registered in registries/methods.json with explicit ImplementationKind.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["registries/methods.json", "src/enter_genomics/registry.py"], "test_refs": ["tests/contracts/test_sis3_contracts.py"]},
        {"id": "INV-006", "statement": "No fabricated independent replication", "meaning": "N_analysis_methods != N_independent_datasets; multiple estimators on shared data do not increase independent dataset count.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/evidence/graph.py"], "test_refs": ["tests/metamorphic/test_platform_metamorphic.py"]},
        {"id": "INV-007", "statement": "No automatic causal promotion", "meaning": "Statistical estimation or association does not automatically promote to causal identification.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/governance/policy.py", "src/enter_genomics/governance/linter.py"], "test_refs": ["tests/metamorphic/test_platform_metamorphic.py"]},
        {"id": "INV-008", "statement": "No automatic clinical promotion", "meaning": "Computational evidence cannot be automatically promoted to clinical validity or clinical utility.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/governance/linter.py", "src/enter_genomics/companion/companion.py"], "test_refs": ["tests/metamorphic/test_platform_metamorphic.py"]},
        {"id": "INV-009", "statement": "Traceable provenance", "meaning": "Every result and bundle carries SHA-256 checksums, plan digests, and package version records.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/workflow/engine.py"], "test_refs": ["tests/workflow/test_end_to_end_study_and_cli.py"]},
        {"id": "INV-010", "statement": "Execution witnesses", "meaning": "Execution outputs carry explicit witness metadata verified by verify-ledger.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/workflow/engine.py"], "test_refs": ["tests/workflow/test_end_to_end_study_and_cli.py"]},
        {"id": "INV-011", "statement": "Experimental quarantine (ADR-005)", "meaning": "Experimental modules and results are quarantined and non-promotable to confirmatory evidence by default.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/governance/policy.py", "src/enter_genomics/experimental/__init__.py"], "test_refs": ["tests/contracts/test_sis3_contracts.py"]},
        {"id": "INV-012", "statement": "Optimized Python guards (python -O)", "meaning": "Scientific guards use explicit conditional checks and exceptions rather than bare assert statements so they remain active under python -O.", "scope": "repository", "documented": True, "enforcement_status": "implemented_and_tested", "source_refs": ["src/enter_genomics/governance/linter.py", "src/enter_genomics/contracts/missingness.py"], "test_refs": ["tests/metamorphic/test_platform_metamorphic.py"]},
    ]
    return {"schema_version": "1.0.0", "invariants": invariants}


def build_glossary_catalog() -> dict[str, Any]:
    terms = [
        {"term": "ENTER-SIS 3.0", "expansion": "ENTER Scientific Interface Specification 3.0", "meaning": "Unified contract layer defining typed missingness, variant harmonization, ScientificResultV3, seven ledgers, and Platform Gates A-P."},
        {"term": "LDSC", "expansion": "Linkage Disequilibrium Score Regression", "meaning": "Summary-statistic framework for SNP heritability, genetic correlation, and partitioned enrichment (packages/enter-ldsc)."},
        {"term": "MAGMA", "expansion": "Multi-marker Analysis of GenoMic Annotation", "meaning": "Gene-level and gene-set association analysis from GWAS summary statistics (packages/enter-magma)."},
        {"term": "TWAS", "expansion": "Transcriptome-Wide Association Study", "meaning": "Molecular prediction and expression-trait association with fine-mapping integration (packages/enter-twas)."},
        {"term": "COLOC", "expansion": "Colocalization", "meaning": "Statistical evaluation of whether two or more traits share genetic signal in a genomic locus (packages/enter-coloc)."},
        {"term": "MR", "expansion": "Mendelian Randomization", "meaning": "Instrumental-variable causal identification framework using genetic variants (packages/enter-mr)."},
        {"term": "CGR-Enter", "expansion": "Context-Guided / Biological-Context Evidence Governance Engine", "meaning": "Multi-omic biological-context integration, perturbation/spatial geometry, and fail-closed adjudication engine (packages/cgr-enter)."},
        {"term": "QTL", "expansion": "Quantitative Trait Locus", "meaning": "Genomic locus associated with variation in a quantitative molecular or organismal trait."},
        {"term": "GWAS", "expansion": "Genome-Wide Association Study", "meaning": "Population-scale association scan of genetic variants against a phenotype."},
        {"term": "ADR", "expansion": "Architecture Decision Record", "meaning": "Versioned engineering record of architectural and governance decisions (for example, ADR-005 experimental quarantine)."},
        {"term": "MISS", "expansion": "Typed Missingness Sentinel", "meaning": "Explicit non-numeric missing state represented by Lifted.missing(...) with a MissingWitness; strictly unequal to 0.0."},
        {"term": "BAR_INCREMENT", "expansion": "Standing Epistemic Bar-Increment Invariant", "meaning": "Integer constant fixed at 0 across ENTER-Genomics and all seven engines signifying that automation must not silently lower evidentiary bars."},
        {"term": "CLI", "expansion": "Command-Line Interface", "meaning": "The enter-genomics executable defined in src/enter_genomics/cli/main.py."},
        {"term": "API", "expansion": "Application Programming Interface", "meaning": "Public Python interfaces exported by enter_genomics and the seven legacy namespaces."},
        {"term": "LLM", "expansion": "Large Language Model", "meaning": "Automated language model consumer of the repository documentation and structured catalogs."},
        {"term": "RAG", "expansion": "Retrieval-Augmented Generation", "meaning": "Selective chunk retrieval over docs/ and docs/catalog/retrieval-index.jsonl."},
    ]
    return {"schema_version": "1.0.0", "terms": terms}


def build_limitations_catalog() -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "limitations": [
            {"id": "LIM-001", "title": "Synthetic demonstration is not empirical validation", "scope": "studies/synthetic_end_to_end/study.json", "detail": "Passing the synthetic end-to-end study proves software orchestration and ledger integrity only, not empirical scientific validity."},
            {"id": "LIM-002", "title": "Platform Gates A-P require empirical artifacts for full empirical sign-off", "scope": "src/enter_genomics/governance/gates.py", "detail": "Without supplied external reference-parity or calibration artifacts, several gates honestly report NOT_RUN or INCONCLUSIVE."},
            {"id": "LIM-003", "title": "Upstream git history requires separate subtree/merge import", "scope": "tools/migration/import_git_histories.sh", "detail": "The packaged archive contains consolidated source trees and SHA-256 baseline manifests; full upstream commit history is attached by running the migration script against GitHub."},
            {"id": "LIM-004", "title": "YAML manifests require optional PyYAML dependency", "scope": "src/enter_genomics/workflow/manifest.py", "detail": "JSON manifests work with standard-library json; YAML manifests require installing enter-genomics[dev] or pyyaml."},
            {"id": "LIM-005", "title": "Optional domain engines must be installed to use lazy facades", "scope": "src/enter_genomics/api/facades.py", "detail": "Accessing enter_genomics.ldsc or other facades without installing the corresponding package raises CapabilityUnavailableError."},
            {"id": "LIM-006", "title": "Legacy engines target ENTER-SIS 2.0/2.1 while platform targets ENTER-SIS 3.0", "scope": "compatibility.toml", "detail": "Cross-engine contracts are bridged at the ENTER-Genomics platform boundary until coordinated minor releases (2.2.0/3.1.0/3.2.0/1.1.0/8.2.0) complete."},
        ],
    }


def build_documentation_catalog() -> dict[str, Any]:
    docs: list[dict[str, Any]] = []
    candidates = [REPO_ROOT / "README.md", REPO_ROOT / "AGENTS.md", REPO_ROOT / "CONTRIBUTING.md", REPO_ROOT / "CHANGELOG.md"]
    candidates += sorted((REPO_ROOT / "docs").rglob("*.md"))
    candidates += sorted((REPO_ROOT / "packages").glob("*/README.md"))
    seen: set[str] = set()
    for p in candidates:
        if not p.exists():
            continue
        rel = p.relative_to(REPO_ROOT).as_posix()
        if rel in seen:
            continue
        seen.add(rel)
        text = p.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        docs.append({
            "path": rel,
            "document_id": fm.get("document_id"),
            "title": fm.get("title"),
            "document_type": fm.get("document_type"),
            "component": fm.get("component"),
            "status": fm.get("status"),
            "bytes": p.stat().st_size,
        })
    return {"schema_version": "1.0.0", "document_count": len(docs), "documents": docs}


def main() -> int:
    ensure_workspace_sys_path()
    pyproject = load_toml(REPO_ROOT / "pyproject.toml")
    compat = load_toml(REPO_ROOT / "compatibility.toml")

    write_json(CATALOG_DIR / "repository.json", build_repository_catalog(pyproject, compat))
    write_json(CATALOG_DIR / "packages.json", build_packages_catalog(compat))
    write_json(CATALOG_DIR / "modules.json", build_modules_catalog())
    write_json(CATALOG_DIR / "public-api.json", build_public_api_catalog())
    write_json(CATALOG_DIR / "cli.json", build_cli_catalog())
    write_json(CATALOG_DIR / "capabilities.json", build_capabilities_catalog())
    write_json(CATALOG_DIR / "contracts.json", build_contracts_catalog())
    write_json(CATALOG_DIR / "invariants.json", build_invariants_catalog())
    write_json(CATALOG_DIR / "glossary.json", build_glossary_catalog())
    write_json(CATALOG_DIR / "limitations.json", build_limitations_catalog())
    write_json(CATALOG_DIR / "documentation.json", build_documentation_catalog())
    print("Built 11 JSON catalogs in docs/catalog/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

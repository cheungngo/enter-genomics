"""Shared deterministic helpers for ENTER-Genomics documentation tooling."""

from __future__ import annotations

import importlib
import inspect
import json
import sys
import tomllib
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]

PACKAGE_SPECS: tuple[dict[str, str], ...] = (
    {"id": "ENG-CORE", "display_name": "ENTER-Core", "dist": "enter-core", "namespace": "enter_core", "path": "packages/enter-core", "src": "packages/enter-core/src", "type": "shared_scientific_contracts", "domain": "Statistical kernels, typed missingness, and scientific contracts"},
    {"id": "ENG-LDSC", "display_name": "ENTER-LDSC", "dist": "enter-ldsc", "namespace": "enter_ldsc", "path": "packages/enter-ldsc", "src": "packages/enter-ldsc", "type": "scientific_engine", "domain": "Genetic architecture, heritability, genetic correlation, and enrichment"},
    {"id": "ENG-MAGMA", "display_name": "ENTER-MAGMA", "dist": "enter-magma", "namespace": "enter_magma", "path": "packages/enter-magma", "src": "packages/enter-magma/src", "type": "scientific_engine", "domain": "Gene association, variant-to-gene mapping, and pathway analysis"},
    {"id": "ENG-TWAS", "display_name": "ENTER-TWAS", "dist": "enter-twas", "namespace": "enter_twas", "path": "packages/enter-twas", "src": "packages/enter-twas", "type": "scientific_engine", "domain": "Molecular prediction, TWAS, and fine-mapping"},
    {"id": "ENG-COLOC", "display_name": "ENTER-COLOC", "dist": "enter-coloc", "namespace": "enter_coloc", "path": "packages/enter-coloc", "src": "packages/enter-coloc/src", "type": "scientific_engine", "domain": "Dense-locus genetic signal sharing and colocalization"},
    {"id": "ENG-MR", "display_name": "ENTER-MR", "dist": "enter-mr", "namespace": "enter_mr", "path": "packages/enter-mr", "src": "packages/enter-mr/src", "type": "scientific_engine", "domain": "Causal identification and instrumental-variable inference"},
    {"id": "ENG-CGR", "display_name": "CGR-Enter", "dist": "cgr-enter", "namespace": "cgr_enter", "path": "packages/cgr-enter", "src": "packages/cgr-enter", "type": "scientific_engine", "domain": "Biological-context evidence integration and fail-closed adjudication"},
    {"id": "ENG-FMAP", "display_name": "ENTER-FMAP", "dist": "enter-fmap", "namespace": "enter_fmap", "path": "packages/enter-fmap", "src": "packages/enter-fmap/src", "type": "research_certification_engine", "domain": "Fine-mapping uncertainty, partial identification, observation resolution, and claim certification"},
    {"id": "ENG-PRS", "display_name": "ENTER-PRS", "dist": "enter-prs", "namespace": "enter_prs", "path": "packages/enter-prs", "src": "packages/enter-prs/src", "type": "experimental_scientific_engine", "domain": "Polygenic prediction contracts, directional distributional transfer, and ensemble identifiability"},
    {"id": "ENG-CELL", "display_name": "ENTER-CELL", "dist": "enter-cell", "namespace": "enter_cell", "path": "packages/enter-cell", "src": "packages/enter-cell/src", "type": "scientific_engine", "domain": "Donor-aware single-cell and pseudobulk genomics with genuine CR2 inference and gene-universe certificates"},
    {"id": "ENG-SPATIAL", "display_name": "ENTER-SPATIAL", "dist": "enter-spatial", "namespace": "enter_spatial", "path": "packages/enter-spatial", "src": "packages/enter-spatial/src", "type": "scientific_engine", "domain": "Spatial transcriptomics coverage certificates, competing spatial null models, and neuropathology bridges"},
)


def ensure_workspace_sys_path() -> None:
    paths = [REPO_ROOT / "src"] + [REPO_ROOT / p["src"] for p in PACKAGE_SPECS]
    for p in paths:
        s = str(p)
        if p.exists() and s not in sys.path:
            sys.path.insert(0, s)


def load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as fh:
        return tomllib.load(fh)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_frontmatter(md_text: str) -> dict[str, Any]:
    if not md_text.startswith("---\n"):
        return {}
    end = md_text.find("\n---\n", 4)
    if end == -1:
        return {}
    block = md_text[4:end]
    meta: dict[str, Any] = {}
    current_key: str | None = None
    for raw_line in block.splitlines():
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if line.startswith("  - ") and current_key is not None:
            meta.setdefault(current_key, [])
            if isinstance(meta[current_key], list):
                meta[current_key].append(line[4:].strip().strip('"' + "'"))
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            k = k.strip()
            v = v.strip()
            current_key = k
            if v == "":
                meta[k] = []
            elif v.lower() == "null":
                meta[k] = None
            elif v.lower() in {"true", "false"}:
                meta[k] = v.lower() == "true"
            else:
                meta[k] = v.strip('"' + "'")
    return meta


def safe_signature(obj: Any) -> str | None:
    try:
        return str(inspect.signature(obj))
    except (TypeError, ValueError):
        return None


def classify_symbol(obj: Any) -> str:
    if inspect.isclass(obj):
        return "class"
    if inspect.isfunction(obj) or inspect.isbuiltin(obj):
        return "function"
    if inspect.ismodule(obj):
        return "module"
    return "constant_or_object"

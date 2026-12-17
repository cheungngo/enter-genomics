---
document_id: ARCH-MAP-001
title: Repository Map
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - repository-map
  - paths
  - navigation
---
# Repository Map

| Path | Contents |
|---|---|
| `src/enter_genomics/api/` | `Study`, `StudyResult`, lazy engine facades (`facades.py`) |
| `src/enter_genomics/cli/` | `enter-genomics` CLI parser and dispatch (`main.py`) |
| `src/enter_genomics/contracts/` | `missingness.py`, `results.py`, `variants.py`, `exchanges.py` |
| `src/enter_genomics/workflow/` | `manifest.py`, `engine.py`, `cache.py`, `rng.py` |
| `src/enter_genomics/evidence/` | `ledgers.py`, `axes.py`, `contradictions.py`, `graph.py` |
| `src/enter_genomics/governance/` | `policy.py`, `gates.py`, `linter.py` |
| `src/enter_genomics/companion/` | Offline 24-section HTML generator (`companion.py`) |
| `packages/` | Seven independently packaged scientific engines |
| `registries/` | Nine centralized governance and method registries |
| `docs/catalog/` | Deterministic JSON/JSONL machine-readable catalogs |
| `tools/documentation/` | Catalog generators, validators, and drift checks |
| `tests/` | Contract, metamorphic, migration, workflow, and documentation tests |

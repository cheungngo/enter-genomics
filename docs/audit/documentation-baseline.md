---
document_id: DOC-AUDIT-001
title: Documentation Baseline Audit
document_type: audit
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - audit
  - baseline
  - inventory
---
# Documentation Baseline Audit

Audited against the consolidated `enter-genomics` v0.1.0 monorepo (`2026-12-17`).

## Inspected authoritative sources
- `pyproject.toml`, `compatibility.toml`, `CITATION.cff`, `CONTRIBUTING.md`, `CHANGELOG.md`
- `src/enter_genomics/cli/main.py` (14 verified CLI subcommands)
- `src/enter_genomics/__init__.py` and all 7 package `__all__` exports (867 verified public symbols across 8 namespaces)
- `src/enter_genomics/evidence/ledgers.py` (7 coordinated ledgers `L1`–`L7`)
- `src/enter_genomics/governance/gates.py` (Platform Gates `A`–`P`)
- `src/enter_genomics/contracts/` (`Lifted`, `MissingReason`, `MissingWitness`, `ScientificResultV3`, `CanonicalVariant`, `VariantUniverse`, `MatrixCertificate`)
- `registries/` (9 centralized registry files)

## Key gaps closed by this documentation release
1. Replaced minimal root `README.md` with the 33-section multi-resolution entry point.
2. Added `AGENTS.md`, `llms.txt`, `llms-full.txt`, and `docs/llm/` guides.
3. Generated deterministic JSON catalogs (`docs/catalog/*.json`) and RAG index (`retrieval-index.jsonl`) directly from live code.
4. Standardized all seven `packages/*/README.md` headers with YAML identity blocks while preserving existing engine documentation.
5. Added `tools/documentation/` generators/validators, `tests/documentation/` automated tests, and `.github/workflows/documentation.yml`.

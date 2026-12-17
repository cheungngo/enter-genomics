---
document_id: ARCH-DEP-001
title: Dependency Graph
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - dependencies
  - dag
  - graph
---
# Dependency Graph

- Runtime core dependencies of `enter-genomics`: `numpy>=1.24`, `scipy>=1.10`.
- Optional engine extras in `pyproject.toml`: `enter-core>=2.1.0`, `enter-ldsc>=3.0.0`, `enter-magma>=3.0.0`, `enter-twas>=3.1.0`, `enter-coloc>=3.1.0`, `enter-mr>=1.0.0`, `cgr-enter>=8.1.0`.
- Study DAG task ordering in `src/enter_genomics/workflow/manifest.py`: `input_validation (core)` → enabled engines in deterministic order (`ldsc`, `magma`, `twas`, `coloc`, `mr`, `cgr`) with explicit upstream task dependencies.

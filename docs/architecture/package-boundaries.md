---
document_id: ARCH-BOUND-001
title: Package Boundaries
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - package-boundaries
  - namespaces
---
# Package Boundaries

- `enter_genomics` owns orchestration, contracts, registries, ledgers, gates, CLI, and Companion reporting.
- `enter_core` owns shared statistical kernels, calibration, and low-level contracts.
- Each domain engine (`enter_ldsc`, `enter_magma`, `enter_twas`, `enter_coloc`, `enter_mr`, `cgr_enter`) owns its domain statistical methods and preserves its standalone Python namespace.

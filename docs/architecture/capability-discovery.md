---
document_id: ARCH-CAP-001
title: Capability Discovery
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - capabilities
  - discovery
  - facades
---
# Capability Discovery

`enter_genomics.discover_capabilities()` (`src/enter_genomics/capabilities.py`) probes each of the seven domain packages without failing on missing optional packages, reporting `ImplementationAvailability` (`available`, `not_installed`, `probe_failed`, `contract_only`, `executed`) and installed vs. baseline versions. Inspect via `enter-genomics capabilities` or `enter-genomics doctor --json`.

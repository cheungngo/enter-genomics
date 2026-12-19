---
document_id: ARCH-OVER-001
title: Architecture Overview
document_type: architecture
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - architecture
  - monorepo
  - enter-sis-3
---
# Architecture Overview

ENTER-Genomics uses an Option-C/Option-B hybrid Python monorepo:
1. `src/enter_genomics/` implements the unified ENTER-SIS 3.0 contract layer, Study Manifest v1 DAG runner, seven-ledger evidence graph, Platform Gates A–P, CLI, and offline 24-section Scientific Companion.
2. `packages/*` preserves all seven scientific engines (`enter-core`, `enter-ldsc`, `enter-magma`, `enter-twas`, `enter-coloc`, `enter-mr`, `cgr-enter`) with their legacy namespaces intact.
3. `registries/` centralizes 9 authoritative method, claim, assumption, obligation, package, capability, migration, reference-backend, and validation-domain registries.

## External validation boundary

`ENTER-Genomics` has zero runtime dependency on `ENTER-VALIDATE`. External validation protocols, comparators, and evidence bundles live in `cheungngo/enter-validate` and are surfaced in `docs/validation/` strictly through SHA-256-verified snapshot locks. See [Validation Architecture](../validation/validation-architecture.md).

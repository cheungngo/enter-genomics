---
document_id: DOC-ARCH-012
title: ENTER-Genomics and ENTER-VALIDATE Architectural Integration
document_type: architecture
component: ENTER-Genomics
scope: cross-repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - architecture
  - enter-validate
  - responsibility-matrix
  - anti-circular-validation
related_documents:
  - validation.lock.toml
  - docs/validation/index.md
  - docs/validation/repository-independence.md
---
# ENTER-Genomics and ENTER-VALIDATE Architectural Integration

## Division of responsibilities

| Responsibility | ENTER-Genomics | ENTER-VALIDATE |
|---|---|---|
| Production scientific engines | Primary | Evaluates |
| ENTER-SIS 4.0 scientific contracts | Primary | Challenges |
| Workflow orchestration & execution | Primary | Evaluates |
| Software unit & metamorphic tests | Primary | Separate validation suites |
| Seven-ledger governance & Platform Gates `A`–`P` | Primary | Challenges (`EV-404`) |
| Validation study design (`EV-101`–`EV-404`) | References | Authoritative |
| Preregistered acceptance criteria & `VAL-01`–`VAL-16` | References | Authoritative |
| Open-access dataset eligibility (`D01`–`D10`) | References | Authoritative |
| Independent reference comparators | References | Authoritative |
| Empirical validation reports | Summarizes | Authoritative |
| Capability documentation & derived snapshots | Authoritative | Supplies original evidence |

## Anti-circular validation rule

> **ENTER-Genomics documentation must never become the authoritative source of its own ENTER-VALIDATE validation results.**

All validation evidence originates from immutable, versioned artifacts in `cheungngo/enter-validate`, pinned via `validation.lock.toml` and `registries/external_validation/snapshots.lock.json`. ENTER-Genomics publishes a traceable, read-only projection without reinterpreting failed, blocked, or inconclusive outcomes.

Organizational separation into two GitHub repositories provides structural decoupling, but does **not** automatically establish independent authorship, independent execution, independent datasets, or independent external replication. Those properties are tracked separately under `V4` and `L5`.

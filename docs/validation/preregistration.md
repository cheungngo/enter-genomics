---
document_id: DOC-VAL-017
title: "Preregistration and Partitioning Discipline"
document_type: validation-specification
component: ENTER-Genomics
scope: external-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - enter-validate
  - scientific-governance
related_documents:
  - docs/validation/index.md
  - docs/validation/validation-status.md
---
# Preregistration and Partitioning Discipline

## Seven distinct study lifecycle states

`REGISTERED` → `PREREGISTERED` → `READY` → `EXECUTING` → `EXECUTED` → `EVIDENCE_VERIFIED` → `EVALUATED`.

An internal preregistration lock (`preregistration.lock.json`) supports protocol integrity and digest verification, but is **not** represented as independent prospective registration with an external third-party registry.

## Locked 40/30/30 partitioning design

ENTER-VALIDATE specifies a 40% development / 30% validation / 30% locked test partition (`thresholds.toml`), grouped to prevent LD and shared-cohort leakage. The existence of the partitioning utility does not establish that held-out locked evaluation (`VAL-11`) has been executed or passed.


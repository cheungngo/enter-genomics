---
document_id: DOC-VAL-016
title: "Dataset Lifecycle and Dependence Taxonomy"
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
# Dataset Lifecycle and Dependence Taxonomy

## Eight-stage dataset lifecycle

`REGISTERED` → `ELIGIBLE` → `ACQUIRED` → `CHECKSUM_VERIFIED` → `PROVENANCE_VERIFIED` → `DEPENDENCE_AUDITED` → `FROZEN` → `AVAILABLE_FOR_EVALUATION`.

## Six-class dataset dependence taxonomy

`VERIFIED_INDEPENDENT`, `KNOWN_OVERLAP`, `POSSIBLE_OVERLAP`, `UNKNOWN_DEPENDENCE`, `IDENTICAL_SOURCE`, `DERIVED_SOURCE`.

Missing overlap metadata is always classified as `UNKNOWN_DEPENDENCE`—never silently treated as `VERIFIED_INDEPENDENT`. Agreement between a GWAS and a derived multivariate phenotype does not automatically constitute independent cohort replication (`VAL-09`).


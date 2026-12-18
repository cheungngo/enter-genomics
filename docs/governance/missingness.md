---
document_id: GOV-MISSINGNESS-001
title: Missingness Semantics
document_type: scientific_contract
component: ENTER-Core
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-002
keywords:
  - missingness
  - MISS
  - Lifted
  - MissingWitness
---
# Missingness Semantics (`INV-002` / `SIS-301`)

Defined in `src/enter_genomics/contracts/missingness.py`. Missing values MUST be represented as `Lifted.missing(MissingReason.<REASON>, source_engine=..., operation_id=..., stage=..., detail=...)`. Calling `float()`, `int()`, `bool()`, or `.unwrap()` on a missing `Lifted` raises `MissingnessViolationError`. Sixteen typed `MissingReason` values distinguish `not_requested`, `not_run`, `source_unavailable`, `input_missing`, `backend_unavailable`, `unsupported_input`, `unaligned_allele`, `ambiguous_variant`, `invalid_scale`, `insufficient_coverage`, `insufficient_information`, `underpowered`, `nonconvergence`, `numerical_failure`, `not_identified`, and `invalid_covariance`.

## ENTER-SIS 3.1 Extended Taxonomy (v0.3.0)

- Added 19 empirical `MissingReason` codes (`GENE_NOT_MEASURED`, `PROBE_AMBIGUOUS`, `CHR_X_NOT_COVERED`, `TRUNCATED_INPUT`, `INSUFFICIENT_DONORS`, etc.) and `MissingDataPolicy` (`STRICT`, `COMPLETE_CASE`, `TRAIN_FOLD_IMPUTATION`, `PARTIAL_PANEL`, `STRUCTURAL_ZERO`, `SENSITIVITY_ONLY`).

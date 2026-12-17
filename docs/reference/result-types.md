---
document_id: REF-RES-001
title: Result Types Reference
document_type: technical_reference
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - results
  - ScientificResultV3
  - Lifted
---
# Result Types Reference

Defined in `src/enter_genomics/contracts/results.py` and `missingness.py`:
- `ScientificResultV3`: frozen dataclass encapsulating `result_id`, `study_id`, `hypothesis_id`, `engine`, `method_id`, `method_version`, `estimand`, `value`, `uncertainty`, `observation_state`, `identification_state`, `validation_state`, `implementation_kind`, `bar_increment`, and `experimental`.
- `Lifted[T]`: missingness-preserving wrapper with `.observed(v)`, `.missing(reason, ...)`, `.is_missing`, `.unwrap()`, and explicit error on `float()`/`int()`/`bool()` coercion of missing values.

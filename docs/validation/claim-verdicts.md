---
document_id: DOC-VAL-011
title: "Scientific Claim Verdicts"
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
# Scientific Claim Verdicts

ENTER-Genomics preserves ENTER-VALIDATE 2.0's nine-value controlled vocabulary for scoped scientific claims:

`SUPPORTED_WITHIN_SCOPE`, `PARTIALLY_SUPPORTED`, `CONTRADICTED`, `INCONCLUSIVE`, `NOT_EVALUATED`, `BLOCKED_DATA`, `BLOCKED_CAPABILITY`, `INVALID_EVIDENCE`, `EXPERIMENTAL_NON_PROMOTABLE`.

## Distinguishing validation outcomes from claim verdicts

A validation outcome of `PASSED` combined with a scientific claim verdict of `CONTRADICTED` is a valid, desirable outcome: it means the validation study successfully falsified an unsupported scientific claim.


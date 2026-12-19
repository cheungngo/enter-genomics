---
document_id: DOC-VAL-014
title: "Statistical Decision Evaluation"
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
# Statistical Decision Evaluation

ENTER-VALIDATE evaluates whether ENTER-Genomics makes scientifically appropriate decisions—not merely whether it emits numerically accurate estimates.

## Three-by-three decision evaluation matrix

| Reference classification | ENTER supports | ENTER rejects | ENTER abstains |
|---|---|---|---|
| Supported | Correct support | False rejection | Missed decision |
| Contradicted | False support | Correct rejection | Missed decision |
| Indeterminate | Unsupported escalation | Unsupported rejection | Correct abstention |

## Key metrics

- **FSAR:** False Scientific Acceptance Rate
- **FSRR:** False Scientific Rejection Rate
- **CAR:** Correct Abstention Rate
- **Decision coverage:** `N_decisive / N_eligible`
- **Selective decision risk:** `N_incorrect_decisive / N_decisive`

## Zero-denominator rule

Whenever a denominator (`N_eligible` or `N_decisive`) is zero, the corresponding metric is explicitly **missing** (`MISSING_ZERO_DENOMINATOR`), never coerced to `0.0` (`MISS != 0.0`). Both coverage and selective risk must be reported together so trivial always-abstain or always-claim strategies remain transparent.


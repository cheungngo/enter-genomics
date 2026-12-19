---
document_id: DOC-VAL-004
title: "Falsification-First Validation Philosophy"
document_type: validation-guide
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
# Falsification-First Validation Philosophy

ENTER-Genomics and ENTER-VALIDATE share a falsification-oriented view of computational genomics: a method is trustworthy not merely when it emits plausible numbers on positive controls, but when it **abstains or fails closed** when the observations cannot identify the claimed biological quantity.

## Core principles

1. **Abstention is a first-class success outcome:** Correctly reporting nonidentifiability (`V3`), weak conditional instruments, or missing molecular panels (`MISS != 0.0`) counts as scientific reliability.
2. **Contradicted claims are validation successes:** A study outcome of `PASSED` paired with a scientific claim verdict of `CONTRADICTED` means the validation programme successfully caught an unsupported claim.
3. **No synthetic substitution for empirical genomics (`VAL-03`):** Synthetic simulations verify software mechanics (`E0`/`E1`) but never substitute for public empirical genomic cohorts (`E2`/`E3`).
4. **No silent promotion (`BAR_INCREMENT = 0`):** Experimental packages (`enter-fmap`, `enter-prs`) remain quarantined under `ADR-005` regardless of numerical reference agreement.


---
document_id: DOC-VAL-025
title: "Scientific Validation FAQ"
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
# Scientific Validation FAQ

**Is ENTER-Genomics scientifically validated?**  
ENTER-Genomics has an established external validation programme (`ENTER-VALIDATE 2.0`, 20 preregistered studies) and a preserved 0.1.0 historical pilot, but it does **not** claim blanket scientific validation. Always inspect [Validation Status](validation-status.md) and the specific engine card.

**Why does the dashboard show `NE` for all engines?**  
`NE` means no qualifying version-bound evidence has been imported for `enter-genomics 0.4.0` yet (`TARGET_REVISION_UNVERIFIED`). It does not mean software tests failed.

**Why is there no overall validation score?**  
Because `V1`–`V5` measure orthogonal properties; averaging them hides failure modes (`VALDOC-INV-007`).

**Does `enter-genomics` require `enter-validate` at runtime?**  
No. ENTER-Genomics has zero runtime dependency on ENTER-VALIDATE.


---
document_id: DOC-SCI-001
title: Statistical Identification, Estimands, and Uncertainty
document_type: scientific-foundation
component: ENTER-Genomics
scope: scientific-methodology
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - identification
  - estimands
  - observational-equivalence
  - partial-identification
  - V3
related_documents:
  - docs/governance/interpretation-boundaries.md
  - docs/validation/validation-dimensions.md
  - docs/evidence/claim-evidence-matrix.md
---
# Statistical Identification, Estimands, and Uncertainty

> **Core scientific principle:** A numerically stable, statistically significant estimate can be produced even when the underlying scientific quantity of interest is not uniquely identified.

## Estimation versus identification

1. **Target estimand:** The precise scientific parameter or causal contrast of interest (e.g., direct causal effect of exposure on outcome, shared causal variant posterior, cell-type-specific expression effect).
2. **Observed information:** Finite-sample GWAS summary statistics, reference LD panels, eQTL prediction weights, or donor-level pseudobulk counts.
3. **Point identification:** Observed distributions plus stated assumptions uniquely determine the target estimand.
4. **Partial identification:** Observed data constrain the estimand to an identified set or interval rather than a single point (e.g., unmeasured pleiotropy bounds in `ENTER-MR`, LD-block observational equivalence in `ENTER-FMAP`).
5. **Observational equivalence:** Distinct biological or causal models generate indistinguishable summary-statistic likelihoods; reporting a single winner without equivalence diagnostics violates `V3` and `DISC-001`–`DISC-008`.
6. **Model-conditional conclusions & abstention:** When identification assumptions fail or required inputs are absent (`MISS != 0.0`), engines must emit typed missingness or explicit abstention rather than silent zero-imputation or overconfident promotion.

## Standardized method specification checklist

Every scientific engine in ENTER-Genomics documents: (1) method identity, (2) scientific question, (3) target estimand, (4) observed inputs, (5) statistical model, (6) assumptions, (7) identification conditions, (8) estimation procedure, (9) uncertainty representation, (10) diagnostic and abstention conditions, (11) ENTER-VALIDATE `V1`–`V5` evidence, and (12) permitted interpretation.

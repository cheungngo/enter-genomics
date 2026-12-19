---
document_id: DOC-VAL-008
title: "Five Non-Collapsed Validation Dimensions (V1–V5)"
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
# Five Non-Collapsed Validation Dimensions (`V1`–`V5`)

Validation is represented strictly as a five-component vector: `V = (V1, V2, V3, V4, V5)`. Collapsing `V1`–`V5` into an average or composite "Validation Score" is strictly prohibited (`VALDOC-INV-007`). A method can be computationally correct (`V1`), empirically unreliable (`V2`), nonidentifiable (`V3`), and properly governed (`V5`) at the same time.

## V1 — Computational correctness

**Question:** Does ENTER-Genomics calculate the quantity it claims to calculate?  
Evaluates mathematical specification, input contracts, reference parity, numerical tolerances, floating-point stability, singular-matrix handling, typed missingness, and deterministic replay. **Does not establish** empirical generalizability or causal validity.

## V2 — Empirical reliability

**Question:** Does the method behave reliably on real public genomic data?  
Evaluates eligible public datasets, variant/LD-reference coverage, genome-build agreement, harmonization, empirical negative controls, positive controls, and dataset sensitivity. **Does not establish** unique causal identification.

## V3 — Statistical identification

**Question:** Does the method correctly distinguish what can and cannot be inferred?  
Evaluates rank deficiency, observational equivalence, fine-mapping ambiguity, weak conditional instruments, shared genetic signal versus mediation, correlated candidate genes, partial identification, and abstention behavior (e.g., Study 083 CCDC71L vs. PRKAR2B, NMNAT2, and GLP1R BMI-independent effects). **Does not establish** external replication or clinical benefit.

## V4 — External reproducibility

**Question:** Can appropriately independent investigators, datasets, or environments reproduce the scoped finding?  
Separates same-environment replay, different-environment replay, independent implementation comparison, independent dataset replication, independent investigator reproduction, cross-population evaluation, and cross-phenotype transfer. **Does not establish** therapeutic efficacy.

## V5 — Scientific governance

**Question:** Does the platform prevent unsupported scientific conclusions?  
Evaluates missingness preservation (`MISS != 0.0`), fallback disclosure, execution provenance, study-plan immutability, claim ceilings, evidence independence, `ADR-005` quarantine, causal/clinical non-escalation, contradiction preservation, and fail-closed behavior under `python -O`. **Does not establish** that a computed statistical result is biologically true.


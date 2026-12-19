---
document_id: DOC-VAL-001
title: "Scientific Validation of ENTER-Genomics"
document_type: validation-index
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
# Scientific Validation of ENTER-Genomics

## 1. Purpose

This documentation domain communicates the external scientific validation programme for **ENTER-Genomics**, its demonstrated evidence, its historical pilot record, its known limitations, and its unresolved obligations—without strengthening, selectively omitting, or reinterpreting the conclusions of the validator.

## 2. Relationship to ENTER-VALIDATE

[ENTER-VALIDATE](https://github.com/cheungngo/enter-validate) (pinned revision `4d9f5b2ef2`, version `2.0.0`) is the canonical external validation programme for ENTER-Genomics. It remains a separate codebase with its own protocols, comparators, acceptance criteria, and evidence bundles. ENTER-Genomics has **zero runtime dependency** on ENTER-VALIDATE. See [Repository Independence](repository-independence.md).

## 3. Central research question

> **Can ENTER-Genomics distinguish conclusions justified by the available genomic observations from conclusions that are numerically plausible but scientifically unsupported?**

Validation success is not defined solely by obtaining significant P-values, narrow confidence intervals, or high posterior probabilities. Correctly recognizing when the data are insufficient, two causal explanations are observationally indistinguishable, or a scientific conclusion must be withheld is a core success criterion. See [Validation Philosophy](validation-philosophy.md).

## 4. Validation principles

- **Falsification-first evaluation:** Studies target explicit failure modes and falsification conditions.
- **No blanket certification:** Engine-level and platform-wide blanket passes are prohibited (`VALDOC-INV-006`).
- **Non-collapsed vector:** Validation is reported as `(V1, V2, V3, V4, V5)`, never as an aggregate score (`VALDOC-INV-007`).
- **Standing invariants:** `BAR_INCREMENT = 0`, `MISS != 0.0`, no synthetic genomic substitution (`VAL-03`), and permanent `python -O` guards.

## 5. Current evidence status

See the auto-generated [Scientific Validation Status Dashboard](validation-status.md) and [Executive Summary](executive-summary.md). At the current pinned baseline (`ev-2.0.0-4d9f5b2ef2-baseline`), `snapshot_status` is `TARGET_REVISION_UNVERIFIED`: the validation programme is established with 20 preregistered principal studies and 36 governance challenges, while version-bound empirical execution against `enter-genomics 0.4.0` remains incomplete.

## 6. Five validation dimensions

See [Validation Dimensions (V1–V5)](validation-dimensions.md): Computational correctness (`V1`), Empirical reliability (`V2`), Statistical identification (`V3`), External reproducibility (`V4`), and Scientific governance (`V5`).

## 7. Evidence hierarchy

See [Evidence Hierarchy (E0–E5)](evidence-hierarchy.md), [Comparator Maturity (C0–C5)](comparator-maturity.md), and [Governance Evidence Classes (G0–G4)](governance-evidence.md).

## 8. Twenty preregistered studies

See the [Preregistered Studies Catalogue](studies/index.md) (`EV-101`–`EV-404`), separated from [Planned Expansion Studies](studies/planned-studies.md) (`EV-501`–`EV-510`) and [Meta-Validation](studies/meta-validation.md) (`EV-700`, `EV-701`–`EV-708`).

## 9. Engine-specific validation

See [Engine-Specific Validation Cards](engines/index.md) covering all seven core engines (`ENTER-Core`, `ENTER-LDSC`, `ENTER-MAGMA`, `ENTER-TWAS`, `ENTER-COLOC`, `ENTER-MR`, `CGR-Enter`), both registered experimental engines (`ENTER-FMAP`, `ENTER-PRS`), and unified orchestration (`ENTER-Genomics`).

## 10. Reference comparators

See [Methods to Comparators Crosswalk](crosswalks/methods-to-comparators.md) and [Comparator Maturity](comparator-maturity.md).

## 11. Statistical acceptance criteria

See [Statistical Decision Evaluation](statistical-evaluation.md) (3×3 decision matrix, FSAR, FSRR, CAR, coverage, and selective risk).

## 12. Validation gates

See [Validation Gates (VAL-01–VAL-16)](validation-gates.md) and [Platform Gates to Validation Crosswalk](crosswalks/platform-gates-to-validation.md).

## 13. Governance challenges

See [Governance Evidence Classes and GOV-001–GOV-036](governance-evidence.md).

## 14. Meta-validation

See [Meta-Validation Programme (EV-700)](meta-validation.md).

## 15. Public data policy

See [Public Data Policy](public-data-policy.md) and [Dataset Dependencies](dataset-dependencies.md).

## 16. Reproducibility

See [Reproducibility Workflows A, B, and C](reproducibility.md) and [Evidence Provenance](evidence-provenance.md).

## 17. Negative findings

See [Negative and Contradictory Findings](reports/negative-findings.md).

## 18. Known limitations

See [Validation Limitations](validation-limitations.md) and [Interpretation Boundaries](interpretation-boundaries.md).

## 19. Outstanding scientific obligations

See [Unresolved Obligations](reports/unresolved-obligations.md), [Study 083 Validation Lessons](crosswalks/study-083-lessons.md), and [Validation Roadmap](validation-roadmap.md).

## 20. Citation and version information

See [Publication and Citation Policy](publication-policy.md), [Validation FAQ](faq.md), and [Snapshots Index](snapshots/index.md).


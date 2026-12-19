---
document_id: DOC-ARCH-SIS4
title: ENTER-SIS 4.0 Architecture
document_type: architecture
component: enter-genomics
status: active
---

# ENTER-SIS 4.0 — Empirical Integration, Identifiability, Resolution and Scientific Discovery

ENTER-Genomics `0.4.0` introduces the **ENTER-SIS 4.0** architecture, extending the consolidated workspace from nine engines to eleven (`enter-cell` and `enter-spatial`) and making execution truth, underidentification, competing-explanation resolution, and formal claim compilation first-class platform invariants (`BAR_INCREMENT = 0`).

## Core Architectural Pillars

1. **Method Execution Truth (`enter_genomics.contracts.method_execution`)**: Every statistical calculation emits a `MethodExecutionCertificate` separating package availability, execution, reference parity, and claim ceilings.
2. **Evidence Independence Graph (`enter_genomics.evidence.independence`)**: Explicitly tracks composite derivations (`DERIVED_FROM`, e.g. `mvAge`) and shared-control biobank clusters (`SHARED_CONTROLS`, e.g. BioBank Japan) rather than collapsing dependent GWAS into a single independent-cohort count.
3. **Phenotype Compatibility & Allele-Frequency Semantics (`enter_genomics.contracts.phenotypes`)**: Guards Cochran's Q and meta-analysis behind unit/estimand compatibility and enforces `MAF != EAF` unless `minor_allele_identity` is verified.
4. **Molecular Resolution & TWAS Reconciliation (`algorithms.molecular_resolution`, `enter_twas.reconciliation`)**: Evaluates competing locus models (`M0`–`M9`) via SVD condition-number diagnostics $\kappa(B_X)$, and replaces invalid cis-ceiling heuristics with covariance-aware Cauchy–Schwarz bounds $|Z_{\text{TWAS}}| \le \sqrt{z^\top R^{-1} z}$.
5. **MR Identification Certificates (`enter_mr.identification`)**: Treats weak conditional instruments (`RESIDUAL_MECHANISM_NOT_IDENTIFIED`) as a first-class output, provides LD-aware Anderson–Rubin tests, and enforces a six-level Drug-Target Proxy Ontology.
6. **Donor-Aware Single-Cell & Spatial Engines (`enter-cell`, `enter-spatial`)**: Distinguishes genuine Bell–McCaffrey `CR2` from `CR1S`, issues `GeneUniverseCertificate` and `SpatialCoverageCertificate` (`FEATURE_NOT_IN_PANEL` vs `TRUE_ZERO_EXPRESSION`), runs layer-restricted spatial nulls with $P_{\min} = 1/(B+1)$, and audits neuropathology–CPS circularity.
7. **Formal Claim Compiler & Scientific Companion 2.0 (`governance.claim_compiler`, `companion.companion_v2`)**: Adjudicates claims across C0–C8, blocks unsupported clinical/causal handoff flags, and provides hard-filtered, source-grounded Q&A, typed connection graphs, and formal problem registers (`studies/083_longevity/`).

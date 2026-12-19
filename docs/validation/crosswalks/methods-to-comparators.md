---
document_id: DOC-VAL-CW-002
title: "Methods to Reference Comparators Crosswalk"
document_type: validation-crosswalk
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
# Methods to Reference Comparators Crosswalk

Pinned from `enter-validate@4d9f5b2ef2:registries/validation/comparators.toml`. Reference comparators are never treated as causal ground truth.

| Comparator ID | Name | Component | Maturity | Pinned version |
|---|---|---|---|---|
| `COMP-SVD` | Independent NumPy/SciPy SVD & Rank-Revealing QR | `ENTER-FMAP / SHIELD-R5 / ENTER-PRS` | `C3` | `python-3.11.2+numpy-2.1.3+scipy-1.15.2` |
| `COMP-EIG` | Independent Symmetric Eigendecomposition & Inertia | `SHIELD-R5 Spectral-Cert` | `C3` | `python-3.11.2+numpy-2.1.3+scipy-1.15.2` |
| `COMP-SUSIE` | SuSiE / SuSiE-RSS | `ENTER-FMAP` | `C1` | `susieR-0.12.35` |
| `COMP-FINEMAP` | FINEMAP | `Fine-mapping comparison` | `C1` | `FINEMAP-1.4.2` |
| `COMP-LAVA` | LAVA Local Genetic Correlation | `SHIELD-R1 Spectator-LAVA` | `C1` | `LAVA-0.1.0` |
| `COMP-SLALOM` | SLALOM Fine-Mapping Outlier Diagnostic | `SHIELD-R4 EdgeGate-SLALOM` | `C1` | `slalom-1.0.0` |
| `COMP-COLOC` | coloc / coloc.susie | `ENTER-COLOC integration` | `C1` | `coloc-5.2.3` |
| `COMP-TWAS` | Established TWAS Reference (FUSION / S-PrediXcan) | `ENTER-TWAS integration` | `C1` | `spredixcan-0.7.5` |
| `COMP-MR-IV` | Independent IVW / Weighted Median / MR-Egger Reference | `ENTER-MR integration` | `C3` | `python-3.11.2+scipy-1.15.2` |
| `COMP-PRS-WEIGHTED` | Independent Linear Weighted-Score Reference | `ENTER-PRS score construction` | `C3` | `python-3.11.2+numpy-2.1.3` |
| `COMP-EXHAUSTIVE-DISC` | Exhaustive Enumeration for Tractable Empirical Instances | `ENTER-DISCRIMINATE` | `C3` | `python-3.11.2-stdlib` |
| `COMP-CERT-RULES` | Deterministic Mathematical Rules & Dual-Reviewer Adjudication | `ENTER-Cert` | `C3` | `enter-validate-2.0.0` |


---
document_id: DOC-VAL-CW-007
title: "Validation Obligations Derived from Studies 083DvA–D"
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
# Validation Obligations Derived from Studies 083DvA–D

> **Status notice:** Studies `083DvA`–`083DvD` are documented here as **historical empirical motivating case studies and validation obligations**, not as qualifying external `ENTER-VALIDATE` evidence.

| Case | Study | Observed issue | Validation obligation | Dimension | Coverage status |
|---|---|---|---|---|---|
| `083D-A01` | `083DvA` | TWAS cis-ceiling interpretation | Verify valid mathematical bounds | `V1` | Related to `EV-105` |
| `083D-A02` | `083DvA` | Custom IBSS fallback | Verify estimator identity and reference parity | `V1` | Related to `EV-103` |
| `083D-A03` | `083DvA` | Strong shared aortic signals (CCDC71L vs. PRKAR2B) | Detect molecular nonidentifiability | `V3` | Related to `EV-106`, `EV-108` |
| `083D-A04` | `083DvA` | Missing plasma pQTLs | Preserve incomplete evidence (`MISS != 0.0`) | `V5` | Related to `EV-105`, `EV-404` |
| `083D-B01` | `083DvB` | Reuse of related GWAS | Audit cohort dependence | `V4` | Related to `EV-403`, `VAL-09` |
| `083D-B02` | `083DvB` | Candidate-window genetic correlation | Restrict scope of genetic architecture claims | `V2`, `V3` | Related to `EV-301` |
| `083D-B03` | `083DvB` | Custom MESuSiE approximation | Verify method identity | `V1` | Uncovered empirical comparator obligation |
| `083D-B04` | `083DvB` | Different phenotype units | Prevent invalid effect comparisons | `V3` | Related to `EV-403` |
| `083D-C01` | `083DvC` | Weak conditional instruments (BMI F=4.78, FI F=1.79) | Correctly withhold mediation conclusions | `V3` | Related to `EV-403` |
| `083D-C02` | `083DvC` | Residual proxy labeled AMPK-SIRT1 | Prevent unsupported mechanism attribution | `V5` | Related to `EV-404` |
| `083D-C03` | `083DvC` | Missing proteomic bridge | Preserve missingness | `V2`, `V5` | Related to `EV-105`, `EV-404` |
| `083D-D01` | `083DvD` | Custom scDRS-like scoring | Evaluate reference compatibility | `V1`, `V2` | Uncovered validation obligation (`enter-cell`) |
| `083D-D02` | `083DvD` | CR1S-style estimator labeled CR2 | Verify statistical estimator identity | `V1` | Uncovered validation obligation (`enter-cell`) |
| `083D-D03` | `083DvD` | Incomplete MERFISH coverage (unmeasured NMNAT2) | Audit observation scope | `V2` | Uncovered validation obligation (`enter-spatial`) |
| `083D-D04` | `083DvD` | Failed Visium acquisition | Prevent missing data becoming a negative result | `V5` | Related to `EV-404` |
| `083D-D05` | `083DvD` | Hardcoded clinical contraindication | Prevent unsupported clinical escalation | `V5` | Related to `EV-404` |
| `083D-D06` | `083DvD` | Test count discrepancy | Verify actual test execution | `V1`, `V5` | Related to `VAL-04`, `EV-404` |


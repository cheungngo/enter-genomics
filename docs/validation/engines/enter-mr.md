---
document_id: DOC-VAL-ENG-006
title: "ENTER-MR — Scientific Validation Card"
document_type: validation-engine-card
component: "ENTER-MR"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "enter-mr"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# ENTER-MR — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-MR` |
| Core engine | `True` |
| Experimental (`ADR-005`) | `False` |
| Active registered studies | [EV-401](../studies/EV-401.md), [EV-402](../studies/EV-402.md), [EV-403](../studies/EV-403.md) |
| Planned studies | `EV-509` |
| Current status | Evidence pending verification |
| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |
| `BAR_INCREMENT` | `0` |

## Dimension vector (V1–V5)

| V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|
| `NE` | `NE` | `NE` | `NE` | `NE` |

`NE` denotes no qualifying version-bound evidence imported for `enter-genomics 0.4.0`.

## Validation scope

- Wald ratios, Fieller confidence sets, IVW, GLS-IVW, PCA-IVW, PC-GMM, and multivariable MR
- Conditional instrument strength, mediation, pleiotropy sensitivity, instrument dependence, weak-instrument inference, and estimand compatibility
- Worked interpretation example (Study 083DvC motivating case, not an executed ENTER-VALIDATE result): FG-based direct proxy conditional F = 38.86, BMI conditional F = 4.78, fasting insulin conditional F = 1.79 -> numerical estimate available, conditional identification failed, mediation proportion withheld, residual mechanism unresolved, clinical implication not established

## Key interpretation boundary

> Numerical MR and MVMR estimates remain diagnostic only when conditional instrument strength fails; mediation proportions and mechanistic labels must be withheld.

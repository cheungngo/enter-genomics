---
document_id: DOC-VAL-ENG-004
title: "ENTER-TWAS — Scientific Validation Card"
document_type: validation-engine-card
component: "ENTER-TWAS"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "enter-twas"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# ENTER-TWAS — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-TWAS` |
| Core engine | `True` |
| Experimental (`ADR-005`) | `False` |
| Active registered studies | [EV-105](../studies/EV-105.md), [EV-106](../studies/EV-106.md), [EV-401](../studies/EV-401.md), [EV-402](../studies/EV-402.md) |
| Planned studies | `EV-507` |
| Current status | Evidence pending verification |
| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |
| `BAR_INCREMENT` | `0` |

## Dimension vector (V1–V5)

| V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|
| `NE` | `NE` | `NE` | `NE` | `NE` |

`NE` denotes no qualifying version-bound evidence imported for `enter-genomics 0.4.0`.

## Validation scope

- Transcript prediction, prediction-weight identity, S-PrediXcan reconstruction, and genotype covariance
- LD conditioning, model coverage, single-SNP versus multi-SNP predictors, and prediction-equivalent models
- Molecular ambiguity and reconciliation obligations (e.g., NMNAT2 in Study 083DvA)

## Key interpretation boundary

> Prediction weights are not equal to marginal QTL coefficients (`Prediction weights != Marginal QTL coefficients`). TWAS association does not establish causal mediation.

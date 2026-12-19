---
document_id: DOC-VAL-ENG-007
title: "CGR-Enter — Scientific Validation Card"
document_type: validation-engine-card
component: "CGR-Enter"
scope: engine-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - engine-card
  - "cgr-enter"
related_documents:
  - docs/validation/engines/index.md
  - docs/validation/validation-status.md
---
# CGR-Enter — Scientific Validation Card

> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).

## Registration summary

| Property | Value |
|---|---|
| Engine ID | `ENG-CGR` |
| Core engine | `True` |
| Experimental (`ADR-005`) | `False` |
| Active registered studies | [EV-107](../studies/EV-107.md), [EV-302](../studies/EV-302.md), [EV-401](../studies/EV-401.md), [EV-402](../studies/EV-402.md), [EV-403](../studies/EV-403.md), [EV-404](../studies/EV-404.md) |
| Planned studies | `EV-510` |
| Current status | Evidence pending verification |
| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |
| `BAR_INCREMENT` | `0` |

## Dimension vector (V1–V5)

| V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|
| `NE` | `NE` | `NE` | `NE` | `NE` |

`NE` denotes no qualifying version-bound evidence imported for `enter-genomics 0.4.0`.

## Validation scope

- Evidence aggregation, independence accounting (`N_analysis_methods != N_independent_datasets`), and source-specific claim ceilings
- Experimental quarantine (`ADR-005`), cross-study handoffs, contradiction management, and biological-context restrictions
- Spatial evidence interpretation, missing-data abstention, and blocking unsupported causal or clinical escalation (principal governance cross-reference: `EV-404`)

## Key interpretation boundary

> Aggregation across multiple analytical methods or cohorts with unverified overlap cannot manufacture independent replication or clinical validity.

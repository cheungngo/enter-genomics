---
document_id: DOC-VAL-003
title: Scientific Validation Status Dashboard
document_type: validation-dashboard
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - dashboard
  - enter-validate
  - status
related_documents:
  - docs/validation/index.md
  - docs/validation/reports/index.md
  - registries/external_validation/snapshots.lock.json
---
# Scientific Validation Status Dashboard

> **Auto-generated from `registries/external_validation/snapshots.lock.json`.** Do not edit by hand; regenerate via `python tools/validation_docs/generate_markdown.py`.

```text
ENTER-GENOMICS SCIENTIFIC VALIDATION DASHBOARD

Target repository:       cheungngo/enter-genomics
Target release:          0.4.0
Target Git commit:       TARGET_REVISION_UNVERIFIED

Validation repository:   cheungngo/enter-validate
Validator release:       2.0.0
Validator Git commit:    4d9f5b2ef2ce5531098372b3760517e6eb701e34

Protocol digest:         977e8216ada1a810b9b4c5f067d51fb52f789ea93db073be7486d7388fdbff26
Threshold digest:        1691e9b25ce34777534bc07a372b5ba8932a0a712213d0add6b6cd8850c02527
Evidence snapshot:       ev-2.0.0-4d9f5b2ef2-baseline
Snapshot status:         TARGET_REVISION_UNVERIFIED
Evidence generated:      2026-12-18T15:05:00Z
Evidence reviewed:       PENDING

Scientific promotion:    DISABLED
BAR_INCREMENT:           0
```

## Engine-by-dimension validation matrix

`NE` means **no qualifying version-bound evidence imported into this dashboard**. It is not a claim that no tests or validation work have occurred. Dimensions `V1`-`V5` are never collapsed into an aggregate validation score (`VALDOC-INV-007`).

| Engine | V1 | V2 | V3 | V4 | V5 | Scientific status |
|---|---|---|---|---|---|---|
| [ENTER-Core](engines/enter-core.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Evidence pending verification |
| [ENTER-LDSC](engines/enter-ldsc.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Evidence pending verification |
| [ENTER-MAGMA](engines/enter-magma.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Evidence pending verification |
| [ENTER-TWAS](engines/enter-twas.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Evidence pending verification |
| [ENTER-COLOC](engines/enter-coloc.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Evidence pending verification |
| [ENTER-MR](engines/enter-mr.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Evidence pending verification |
| [CGR-Enter](engines/cgr-enter.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Evidence pending verification |
| [ENTER-FMAP](engines/enter-fmap.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Experimental |
| [ENTER-PRS](engines/enter-prs.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Experimental |
| [ENTER-Genomics orchestration](engines/enter-genomics.md) | `NE` | `NE` | `NE` | `NE` | `NE` | Evidence pending verification |

### Workspace packages not yet registered in ENTER-VALIDATE 2.0

| Package | Registration status | Note |
|---|---|---|
| `ENTER-Cell` (`ENG-CELL`) | `NO_REGISTERED_EV_STUDY` | Added in ENTER-Genomics 0.4.0; not yet registered in ENTER-VALIDATE 2.0 engine_coverage.toml. |
| `ENTER-Spatial` (`ENG-SPATIAL`) | `NO_REGISTERED_EV_STUDY` | Added in ENTER-Genomics 0.4.0; not yet registered in ENTER-VALIDATE 2.0 engine_coverage.toml. |

## Three separated report families

Following ENTER-VALIDATE 2.0, infrastructure readiness, scientific validation, and independent reproduction are strictly separated. A green infrastructure report never makes scientific validation green automatically.

| Report family | Current status | Detail |
|---|---|---|
| [Infrastructure readiness](reports/infrastructure-readiness.md) | `PINNED_METADATA_VERIFIED` | Source registries, 20 study manifests, 36 governance challenge definitions, and SHA-256 digests verified against `enter-validate@4d9f5b2ef2`. |
| [Scientific validation](reports/scientific-validation.md) | `NOT_VERIFIED` (`TARGET_REVISION_UNVERIFIED`) | No version-bound empirical execution against `enter-genomics 0.4.0` has been imported; empirical runner remains `BLOCKED_CAPABILITY` (preflight only). |
| [Independent reproduction](reports/independent-reproduction.md) | `NOT_STARTED` | Independent third-party reproduction has not been demonstrated (`VAL-16 = NOT_STARTED`). |

## Historical pilot and open negative findings

- [Historical ENTER-VALIDATE 0.1.0 pilot report](reports/historical-pilot.md) — preserved separately as `HISTORICAL_ONLY` (`18/18` initial governance challenges `GOV-001`-`GOV-018`, `PGS005000` `LEVEL_A_PUBLISHED_RETRIEVED`, `5 PASSED / 10 BLOCKED_DATA / 1 NOT_STARTED` gates).
- [Negative and contradictory findings](reports/negative-findings.md) — `4` open/historical findings retained (`VALDOC-INV-011`).
- [Unresolved validation obligations](reports/unresolved-obligations.md) — explicit blockers required before any version-bound scientific pass.

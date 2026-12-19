---
document_id: DOC-VAL-032
title: Unresolved Validation Obligations Register
document_type: validation-register
component: ENTER-Genomics
scope: external-validation
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - unresolved-obligations
  - validation
  - gaps
  - enter-validate
related_documents:
  - docs/validation/reports/unresolved-obligations.md
  - docs/development/documentation-audit.md
---
# Unresolved Validation Obligations Register

This register tracks open validation and evidence obligations for `ENTER-Genomics 0.4.0` against pinned `ENTER-VALIDATE 2.0.0 @ 4d9f5b2ef2`.

| Obligation ID | Obligation | Priority | Current condition |
|---|---|---|---|
| `OBL-001` | Pin exact evaluated `enter-genomics` Git commit in `snapshots.lock.json` and `validation.lock.toml` | Critical | `TARGET_REVISION_UNVERIFIED` (`target.commit = null`) |
| `OBL-002` | Execute and import version-bound empirical results for `EV-101`–`EV-304` (16 primary studies) | High | `INCOMPLETE` (`NOT_VERIFIED`) |
| `OBL-003` | Execute and import version-bound results for `EV-401`–`EV-404` (4 integrated studies) | High | `INCOMPLETE` (`NOT_VERIFIED`) |
| `OBL-004` | Execute full `GOV-001`–`GOV-036` governance challenge suite against `0.4.0` commit | High | Historical 0.1.0 pilot covered `GOV-001`–`GOV-018` only |
| `OBL-005` | Establish independent external reproduction (`V4`) artifacts | High | `NOT_ESTABLISHED` platform-wide |
| `OBL-006` | Register `enter-cell` (`ENG-CELL`) and `enter-spatial` (`ENG-SPATIAL`) in `ENTER-VALIDATE` | Medium | `NO_REGISTERED_EV_STUDY` |
| `OBL-007` | Populate capability-level `V1`–`V5` results in `docs/catalog/capability-evidence.json` from verified artifacts | High | All capabilities currently `NOT_EVALUATED` |
| `OBL-008` | Maintain permanent `E5` clinical non-claim boundary | Standing | `NOT_ESTABLISHED` (out of scope) |

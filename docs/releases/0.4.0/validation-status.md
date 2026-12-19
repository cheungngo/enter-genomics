---
document_id: DOC-REL-040-001
title: "Release 0.4.0 — Scientific Validation Status"
document_type: release-validation
component: ENTER-Genomics
scope: release
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - release-0.4.0
  - validation-status
  - enter-validate
related_documents:
  - docs/releases/0.4.0/evidence-compatibility.md
  - docs/validation/validation-status.md
  - CHANGELOG.md
---
# Release 0.4.0 — Scientific Validation Status

Software releases and validation evidence snapshots are versioned independently:

- **ENTER-Genomics release:** `0.4.0` (`ENTER-SIS 4.0`)
- **Documentation schema:** `ENTER-DOCS 2.0`
- **Pinned ENTER-VALIDATE release:** `2.0.0` (`4d9f5b2ef2ce5531098372b3760517e6eb701e34`)
- **Snapshot ID:** `ev-2.0.0-4d9f5b2ef2-baseline`
- **Target revision status:** `TARGET_REVISION_UNVERIFIED` (`target.commit = null`)

## Release-scoped evidence posture

- **Exact `0.4.0` empirical evidence:** None imported yet (`NOT_EVALUATED` across `V1`–`V5`).
- **Historical evidence:** `PGS005000` (`D08`/`D09`) and `GOV-001`–`GOV-018` pilot records remain historical and do not certify `0.4.0`.
- **Newly added `0.4.0` packages:** `enter-cell` (`0.1.0`) and `enter-spatial` (`0.1.0`) carry `NO_REGISTERED_EV_STUDY`.
- **Unchanged restrictions:** ADR-005 experimental quarantine active; clinical validation `NOT_ESTABLISHED`; `BAR_INCREMENT = 0`.

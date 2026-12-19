---
document_id: DOC-EVID-000
title: Scientific Evidence Summary
document_type: evidence-summary
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - evidence
  - enter-validate
  - capabilities
  - claims
related_documents:
  - docs/evidence/index.md
  - docs/evidence/capability-evidence-matrix.md
  - docs/evidence/claim-evidence-matrix.md
  - docs/evidence/negative-results.md
---
# Scientific Evidence Summary

ENTER-DOCS 2.0 organizes scientific evidence around **capability-level traceability**:

```text
Scientific capability -> Method -> Implementation -> Software tests
    -> ENTER-VALIDATE study -> Public dataset & independent comparator
    -> Preregistered criteria -> Version-bound result -> E0–E5 level -> Permitted claim
```

## Current platform-wide evidence posture (`0.4.0`)

- **Pinned validator snapshot:** `ev-2.0.0-4d9f5b2ef2-baseline` (`TARGET_REVISION_UNVERIFIED`).
- **Aggregate validation scores:** Prohibited (`V1`–`V5` are always reported separately).
- **Historical pilot evidence:** PGS Catalog `PGS005000` (`D08`/`D09`) and `GOV-001`–`GOV-018` pilot records exist historically and are preserved as historical artifacts, not current `0.4.0` passes.
- **Unregistered 0.4.0 engines:** `enter-cell` (`ENG-CELL`) and `enter-spatial` (`ENG-SPATIAL`) carry `NO_REGISTERED_EV_STUDY`.
- **Policy locks:** `BAR_INCREMENT = 0`, `MISS != 0.0`, ADR-005 experimental quarantine active.

Navigate to the [Evidence portal](evidence/index.md), [Capability-to-evidence matrix](evidence/capability-evidence-matrix.md), [Claim-to-evidence matrix](evidence/claim-evidence-matrix.md), and [Negative results register](evidence/negative-results.md).

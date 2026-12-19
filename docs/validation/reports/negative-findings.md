---
document_id: DOC-VAL-REP-005
title: "Negative and Contradictory Findings"
document_type: validation-report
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
# Negative and Contradictory Findings

Negative, blocked, and contradictory findings are permanently retained across all snapshot regenerations (`VALDOC-INV-011`, `VD-033`, `VD-034`).

| Finding ID | Category | Status | Description |
|---|---|---|---|
| `NF-001` | `DISPATCHER_PROVENANCE_GAP` | `OPEN` | Inspected ENTER-VALIDATE dispatcher assigns the same repository Git SHA to both target_commit and validator_commit; distinct target and validator revisions must be independently captured before version-bound scientific passes. |
| `NF-002` | `EMPIRICAL_EXECUTION_INCOMPLETE` | `OPEN` | Inspected empirical, locked, and reproduction execution branches generate an empirical preflight artifact and leave the scientific acceptance decision unset (BLOCKED_CAPABILITY). |
| `NF-003` | `PILOT_DATA_BLOCKED_GATES` | `HISTORICAL_OPEN` | Historical 0.1.0 pilot recorded 10 of 16 validation gates as BLOCKED_DATA and VAL-16 as NOT_STARTED; study-specific gate and dimension outcome collections remain empty. |
| `NF-004` | `UNREGISTERED_V040_PACKAGES` | `OPEN` | Packages enter-cell (0.1.0) and enter-spatial (0.1.0) added in ENTER-Genomics 0.4.0 do not yet have registered study coverage in ENTER-VALIDATE 2.0 engine_coverage.toml. |


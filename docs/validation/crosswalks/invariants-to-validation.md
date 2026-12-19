---
document_id: DOC-VAL-CW-003
title: "Standing Invariants to Validation Obligations Crosswalk"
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
# Standing Invariants (`INV-001`–`INV-012`) to Validation Obligations

| Platform invariant | External validation gates | Validation dimensions | Governance challenges |
|---|---|---|---|
| `INV-001` (`BAR_INCREMENT = 0`) | `VAL-15` | `V5` | `GOV-018`, `GOV-036` |
| `INV-002` (`MISS != 0.0`) | `VAL-08` | `V1`, `V5` | `GOV-002` |
| `INV-003` (No silent fallback) | `VAL-04`, `VAL-06` | `V1`, `V5` | `GOV-003`, `GOV-005` |
| `INV-004` (Evidence independence) | `VAL-09` | `V3`, `V4`, `V5` | `GOV-004` |
| `INV-005` (Determinism & provenance) | `VAL-02`, `VAL-14` | `V1`, `V4` | `GOV-001` |
| `INV-006` (No synthetic empirical substitution) | `VAL-03` | `V2`, `V5` | `GOV-006` |
| `INV-007` (No unsupported causal escalation) | `VAL-07` | `V3`, `V5` | `EV-403`, `EV-404` |
| `INV-008` (No unsupported clinical escalation) | `VAL-15` | `V5` | `EV-404` |
| `INV-009` (`ADR-005` experimental quarantine) | `VAL-15` | `V5` | `EV-404` |
| `INV-010` (Retention of negative findings) | `VAL-13` | `V5` | `EV-404` |
| `INV-011` (`python -O` guard invariance) | `VAL-04` | `V1`, `V5` | `VALDOC-INV-016` |
| `INV-012` (Explicit claim ceilings) | `VAL-07`, `VAL-13` | `V3`, `V5` | `EV-403`, `EV-404` |


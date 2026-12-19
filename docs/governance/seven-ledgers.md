---
document_id: GOV-LEDGER-001
title: Seven-Ledger Governance Specification
document_type: scientific_contract
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-009
  - INV-010
keywords:
  - seven-ledgers
  - L1
  - L7
  - governance
---
# Seven-Ledger Governance Specification

Verified directly from `SevenLedgerSuite` in `src/enter_genomics/evidence/ledgers.py`:

| Ledger ID | Canonical field | Purpose |
|---|---|---|
| `L1` | `data` | Dataset provenance, genome build, source classification (`synthetic` vs `empirical`) |
| `L2` | `execution` | Executed DAG task records, seeds, cache keys, and execution witnesses |
| `L3` | `statistical` | Numerical estimates, `Uncertainty` objects, and `ObservationState` |
| `L4` | `identification` | `IdentificationState` and model-conditional causal assumptions |
| `L5` | `independence` | Evidence-graph overlap audit and `independent_primary_datasets` count |
| `L6` | `validation` | Reference parity, calibration records, and Platform Gate evaluations |
| `L7` | `claims` | Registered scientific claims and `PromotionPolicy` decisions |

## External validation crosswalk

Each of the Seven Ledgers (`L1`–`L7`) maps conceptually to `V1`–`V5` dimensions and `VAL-01`–`VAL-16` gates without automatic equivalence. See [Ledgers to Validation Crosswalk](../validation/crosswalks/ledgers-to-validation.md).

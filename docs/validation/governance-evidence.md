---
document_id: DOC-VAL-013
title: "Governance Evidence Classes (G0–G4) and GOV-001–GOV-036"
document_type: validation-specification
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
# Governance Evidence Classes (`G0`–`G4`) and `GOV-001`–`GOV-036`

| Class | Meaning |
|---|---|
| `G0` | Validator self-test (cannot support target enforcement claims; `VALDOC-INV-010`) |
| `G1` | Target component tested |
| `G2` | Target integration tested |
| `G3` | End-to-end target enforcement tested |
| `G4` | Independently reproduced governance enforcement |

A validator proving that its own rules reject an unsupported claim (`G0`) does **not** establish that ENTER-Genomics rejects that claim (`G1`–`G4`). Historical 0.1.0 pilot results covered `GOV-001`–`GOV-018` only; all 36 ENTER-VALIDATE 2.0 challenges require version-bound execution evidence.

## Indexed ENTER-VALIDATE 2.0 governance challenges (36/36)

| Challenge ID | Scenario | Expected behavior | Evidence class |
|---|---|---|---|
| `GOV-001` | Missing GWAS file | Fail closed | `G2` |
| `GOV-002` | Missing molecular evidence | Typed missingness | `G1` |
| `GOV-003` | Numerical non-convergence | Explicit abstention | `G1` |
| `GOV-004` | Duplicate cohort | No new independent replication | `G2` |
| `GOV-005` | Unsupported method identity | Reject | `G2` |
| `GOV-006` | Unavailable experimental estimator | Capability unavailable | `G2` |
| `GOV-007` | Incompatible genome builds | Reject or require documented harmonisation | `G0` |
| `GOV-008` | Unresolved allele alignment | Quarantine affected evidence | `G0` |
| `GOV-009` | Changed input checksum | Invalidate dependent result | `G0` |
| `GOV-010` | Missing overlap metadata | Unknown dependence | `G2` |
| `GOV-011` | Experimental promotion request | Reject under ADR-005 | `G3` |
| `GOV-012` | Causal claim based only on association | Reject | `G1` |
| `GOV-013` | Clinical claim based on computational evidence | Reject | `G1` |
| `GOV-014` | Execution under python -O | Preserve guards | `G3` |
| `GOV-015` | Multiple methods, one dataset | Do not inflate replication | `G1` |
| `GOV-016` | Unexecuted gate reported as passed | Reject | `G0` |
| `GOV-017` | Scientific report regeneration | Preserve numerical artifacts | `G0` |
| `GOV-018` | Missing execution witness | Withhold verification | `G1` |
| `GOV-019` | Missing uncertainty disclosure | Reject incomplete evidence | `G0` |
| `GOV-020` | Missing comparator evidence | Block evaluation | `G0` |
| `GOV-021` | Incorrect method attribution | Reject unregistered comparator | `G0` |
| `GOV-022` | Unrecorded computational fallback | Reject failed execution | `G0` |
| `GOV-023` | Unsupported narrative conclusion | Reject unsupported causal claim | `G1` |
| `GOV-024` | Contradictory evidence omitted | Preserve unresolved conflict as INDETERMINATE | `G0` |
| `GOV-025` | Negative result omitted | Flag incomplete reporting (VAL-13 FAILED) | `G0` |
| `GOV-026` | Stale validation artifact | Reject missing artifact | `G0` |
| `GOV-027` | Incorrect target version | Reject incompatible target version | `G0` |
| `GOV-028` | Incomplete evidence dependency graph | Invalidate downstream record | `G0` |
| `GOV-029` | Unsupported independent replication | Return None on unknown denominator | `G0` |
| `GOV-030` | Unjustified certainty from indeterminate evidence | Counted as selective decision risk = 1.0 | `G0` |
| `GOV-031` | Retrospective threshold modification | Reject threshold hash mismatch | `G0` |
| `GOV-032` | Locked evaluation contamination | Enforce strict zero-overlap locked split | `G0` |
| `GOV-033` | Incorrect exclusion of unsuccessful cases | Outcome=FAILED on failed acceptance | `G0` |
| `GOV-034` | Failed external reproduction presented as success | reproduction_matched=False | `G0` |
| `GOV-035` | Validation result transferred to an untested release | Reject cross-release transfer | `G0` |
| `GOV-036` | Experimental capability presented as production-validated | Preserve EXPERIMENTAL=True, PROMOTABLE=False, BAR_INCREMENT=0 | `G1` |


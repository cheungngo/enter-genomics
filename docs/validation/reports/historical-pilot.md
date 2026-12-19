---
document_id: DOC-VAL-REP-004
title: "Historical ENTER-VALIDATE 0.1.0 Pilot Report"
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
# Historical ENTER-VALIDATE 0.1.0 Pilot Report

> **Historical record (`HISTORICAL_ONLY`).** This page preserves the initial ENTER-VALIDATE `0.1.0` pilot report verbatim and must never be overwritten by or conflated with ENTER-VALIDATE `2.0.0` results (`VALDOC-INV-020`).

- **Source artifact:** `cheungngo/enter-validate@4d9f5b2ef2ce5531098372b3760517e6eb701e34:reports/enter_validate_pilot_report.json`
- **SHA-256:** `6b9e54611acd73130afde2f0b421b23a5f324078cc2b82f0a4088d8f7519341e`
- **Programme version:** `0.1.0`
- **Target revision verified:** `false` (to be independently verified)
- **Scientific promotion:** `NONE` (`BAR_INCREMENT = 0`)

## Public PGS Catalog pilot (`PGS005000`, Height, 1,286,612 variants)

Audit classification: `LEVEL_A_PUBLISHED_RETRIEVED` (`2/2` checksum entries `D08` and `D09` verified).

| PPM ID | Evaluation population | Published β | Published R² |
|---|---|---:|---:|
| `PPM022132` | European | `0.328` | `0.202` |
| `PPM022138` | African American or Afro-Caribbean | `0.216` | `0.079` |
| `PPM022139` | Hispanic or Latin American | `0.253` | `0.125` |

- **Permitted interpretation:** Public resource retrieval, `2/2` checksum matches (`D08`, `D09`), and published performance retrieval illustrating population transferability.
- **Prohibited interpretation:** ENTER-PRS independently reproduced these estimates, attained these R² values, validated on a new cohort, established ancestry transfer, or demonstrated clinical utility.

## Historical governance pilot (`GOV-001`–`GOV-018`)

- **Scope:** `GOV-001` to `GOV-018` (`18/18` reported passed in `0.1.0`; does **not** cover the expanded 36-challenge `2.0.0` suite).
- **Historical gate summary:** `5 PASSED`, `10 BLOCKED_DATA`, `1 NOT_STARTED` (`16` total).


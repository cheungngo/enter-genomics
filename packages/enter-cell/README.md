---
document_id: DOC-PKG-CELL
title: ENTER-CELL
document_type: package_readme
component: enter-cell
component_id: ENG-CELL
status: active
---

# ENTER-CELL

ENTER-CELL is the optional single-cell and pseudobulk genomics engine for [ENTER-Genomics](https://github.com/cheungngo/enter-genomics) (ENTER-SIS 4.0).

It enforces donor-level independence, separates genuine bias-reduced CR2 cluster-robust inference from CR1S-type multipliers, distinguishes reference scDRS from pseudobulk matched-control scores, and issues explicit Gene Universe Certificates.

## Quick Facts

| Property | Value |
|---|---|
| Distribution | `enter-cell` |
| Python namespace | `enter_cell` |
| Current version | `0.1.0` |
| Interface target | ENTER-SIS 4.0 |
| Standing invariant | `BAR_INCREMENT = 0` |
| License | MIT |

## External scientific validation

`enter-cell` was introduced in `enter-genomics 0.4.0` and does not yet have registered study coverage in `ENTER-VALIDATE 2.0` (`NF-004`). See [Unresolved Obligations](../../docs/validation/reports/unresolved-obligations.md) (`BAR_INCREMENT = 0`).

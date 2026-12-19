---
document_id: DOC-PKG-SPATIAL
title: ENTER-SPATIAL
document_type: package_readme
component: enter-spatial
component_id: ENG-SPATIAL
status: active
---

# ENTER-SPATIAL

ENTER-SPATIAL is the optional spatial transcriptomics and neuropathology integration engine for [ENTER-Genomics](https://github.com/cheungngo/enter-genomics) (ENTER-SIS 4.0).

It distinguishes missing panel features (`FEATURE_NOT_IN_PANEL`) from zero expression, audits spatial cell retention across donors and cortical layers, implements competing spatial null models with explicit empirical $P_{\min} = 1/(B+1)$ resolution reporting, and audits neuropathology-CPS circularity.

## Quick Facts

| Property | Value |
|---|---|
| Distribution | `enter-spatial` |
| Python namespace | `enter_spatial` |
| Current version | `0.1.0` |
| Interface target | ENTER-SIS 4.0 |
| Standing invariant | `BAR_INCREMENT = 0` |
| License | MIT |

## External scientific validation

`enter-spatial` was introduced in `enter-genomics 0.4.0` and does not yet have registered study coverage in `ENTER-VALIDATE 2.0` (`NF-004`). See [Unresolved Obligations](../../docs/validation/reports/unresolved-obligations.md) (`BAR_INCREMENT = 0`).

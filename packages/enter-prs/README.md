---
document_id: DOC-PKG-PRS
title: ENTER-PRS
document_type: package_readme
component: enter-prs
component_id: ENG-PRS
status: active
---

# ENTER-PRS (`enter-prs` v0.1.0)

ENTER-PRS is the ninth workspace package of [ENTER-Genomics](https://github.com/cheungngo/enter-genomics), established under **ENTER-SHIELD** (`SHIELD-R3: Pullback-XPASS`) targeting compatibility with the ENTER-SIS 3.0 interface architecture.

## Quick Facts

| Property | Value |
|---|---|
| Distribution | `enter-prs` |
| Python namespace | `enter_prs` |
| Component ID | `ENG-PRS` |
| Current version | `0.1.0` |
| Interface target | ENTER-SIS 3.0 compatibility target |
| Standing invariant | `BAR_INCREMENT = 0` |
| Scientific status | Experimental, contract-only, non-promotable under ADR-005 |
| License | MIT |

## Core Contracts and Primitives

- Explicit source-to-target directional transfer (`DirectedTransferContract`), without hard-coded ancestry hierarchies.
- Strict separation between polygenic prediction weights (`PolygenicWeightSet`) and TWAS molecular prediction weights (`PredictionWeightSet`).
- Bounded-loss total-variation transfer sensitivity (`bounded_loss_tv_bound`) and feature-vs-joint non-identification safeguards.
- Ensemble stacking geometry (`assess_stacking_geometry`) distinguishing combined prediction stability from component-weight identifiability.
- Discovery, tuning, calibration, and evaluation cohort overlap accounting (`CohortOverlapStatus`).

## Scientific Boundaries

- No reference PRS estimator parity (LDpred2, XPASS, PRS-CSx, CT-SLEB, PolyPred+, PROSPER, X-Wing, SBayesRC, mv-SBayesRC) is claimed.
- Cohort prediction performance is not clinical validation and cannot generate individual medical recommendations.

## External scientific validation

External validation obligations and non-collapsed `V1`–`V5` status for `enter-prs` are documented in [`docs/validation/engines/enter-prs.md`](../../docs/validation/engines/enter-prs.md) and the root [Scientific Validation Status Dashboard](../../docs/validation/validation-status.md). Registered study coverage is not a blanket pass (`BAR_INCREMENT = 0`).
## Scientific validation and interpretation boundaries

> **Experimental quarantine (ADR-005):** This package is quarantined for research and evaluation only; automatic scientific promotion is disabled.

This package (`enter-prs` `0.1.0`, Engine ID `ENG-PRS`) is part of the `ENTER-Genomics 0.4.0` (`ENTER-SIS 4.0`) platform. Scientific validation is capability-specific, revision-scoped, and evaluated externally through **[ENTER-VALIDATE](https://github.com/cheungngo/enter-validate)** (`2.0.0 @ 4d9f5b2ef2`, target revision status `TARGET_REVISION_UNVERIFIED`).

- **Registered ENTER-VALIDATE studies:** `EV-201, EV-202, EV-203, EV-204`
- **Critical boundary:** Quarantined under ADR-005. Polygenic score transfer across ancestries or cohorts is not clinically validated (`E5` out of scope).
- **Standing policies:** `BAR_INCREMENT = 0`, `MISS != 0.0`, clinical validation `NOT_ESTABLISHED`. Package availability and passing unit tests do not independently establish empirical reliability (`V2`), statistical identification (`V3`), or external reproducibility (`V4`).
- **References:** [`docs/engines/enter-prs.md`](../../docs/engines/enter-prs.md) · [`docs/validation/engines/enter-prs.md`](../../docs/validation/engines/enter-prs.md) · [`docs/evidence/capability-evidence-matrix.md`](../../docs/evidence/capability-evidence-matrix.md) · [`docs/known-limitations.md`](../../docs/known-limitations.md)

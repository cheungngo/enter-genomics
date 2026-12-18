---
document_id: DOC-RES-DISC-001
title: ENTER-DISCRIMINATE Research Initiative
status: experimental
---

# ENTER-DISCRIMINATE: Quantitative Statistical Identification, Evidence Supply and Robust Inference

ENTER-DISCRIMINATE is a coordinated cross-package research initiative under **ENTER-SIS 3.0** (`BAR_INCREMENT = 0`, ADR-005 quarantined, non-promotable, `executable_estimator = false`) spanning 14 registered programs (`DISC-R1` through `DISC-R14`), 44 invariants (`DISC-INV-001..044`), and 70 registered proof obligations (`DISC-PO-001..070`).

## Registered Programs (`DISC-R1`–`DISC-R14`)

- **DISC-R1 (`ENTER-SEPARATE`)**: Principal-angle subspace separation between signal and nuisance representations (`src/enter_genomics/discriminate/diagnostics.py`).
- **DISC-R2 (`ENTER-SUPPLY`)**: External vs outcome-fitted annotation and evidence supply certification.
- **DISC-R3 (`ENTER-ALIAS-COLOC`)**: High-LD variant aliasing ambiguity detection in regional colocalization loci.
- **DISC-R4 (`ENTER-QUOTIENT-TWAS`)**: Scale-invariant quotient-space target estimability for TWAS prediction weight matrices.
- **DISC-R5 (`ENTER-MARGIN-MR`)**: Sign-identification margin under bounded horizontal pleiotropy.
- **DISC-R6 (`ENTER-DEPEND`)**: Explicit pairwise dataset/reference dependence classification (`UNKNOWN_DEPENDENCE` vs `VERIFIED_INDEPENDENT`).
- **DISC-R7 (`ENTER-STABLE-LD`)**: Spectral-gap perturbation stability bounds for LD matrices.
- **DISC-R8 (`ENTER-CANCEL`)**: Three-width smooth-scaling bias cancellation diagnostic.
- **DISC-R9 (`ENTER-SEQUENTIAL`)**: Adaptive Gaussian data-fission sequential reuse budget accounting.
- **DISC-R10 (`ENTER-ENCLOSE`)**: Identified-set minimax enclosure bounds.
- **DISC-R11 (`Enter-FibreMinimax` v1.1)**: Exact bounded-fibre point identification separating `STRUCTURAL_ESTIMABILITY` ($c_\perp = 0$) from `CONSTRAINT_INDUCED_UNIQUENESS` ($\|A^+ y\|_2 = R$), plus strengthened exact scalar minimax equality $\mathcal{M} = \Phi$ with `row_space_noise_scale` (`src/enter_genomics/discriminate/algos_a.py`).
- **DISC-R12 (`Enter-ReuseBudget` v1.1)**: Conditionally Gaussian adaptive reuse budget (`CONDITIONALLY_GAUSSIAN`, not unconditional independence) with safe terminal allocation ($C_{\text{rem}} = \alpha_k \to$ `TERMINAL_ALLOCATION` / `NO_RESIDUAL_STATISTIC`).
- **DISC-R13 (`Enter-ChronoDAG` v1.1)**: Separates `COMPATIBLE`, `PRECEDES`, `DIRECT_EDGE`, and `REACHABLE`; enforces `r_13 = 0` as zero linear correlation only; detects triplewise-PSD-but-globally-indefinite matrices (e.g., 4D equicorrelation $-0.4$); refuses universal import of `P2-Slope-A` bounds.
- **DISC-R14 (`Enter-MultiWidth` A/B/C v1.1)**: Splits into MultiWidth-A (three-width cancellation), MultiWidth-B (spectral gap emitting `GAP_CONDITION_NOT_SATISFIED` / `STABILITY_UNRESOLVED` rather than proven instability), and MultiWidth-C (convex-hull distance dual emitting `HULL_MEMBERSHIP_WITNESSED` cleanly for interior points without dividing by zero).

All experimental solvers are inspected and verified via `enter-genomics discriminate inspect`, `enter-genomics discriminate verify`, and `enter-genomics discriminate errata`.

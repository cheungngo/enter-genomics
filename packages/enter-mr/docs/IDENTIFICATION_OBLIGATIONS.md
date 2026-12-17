# Identification Obligations Registry

This register tracks unresolved causal identification obligations that `enter-mr` surfaces explicitly rather than concealing behind point estimates.

1. **OBL-01 — Unrestricted direct effects**: For any `theta'`, `alpha_j' = alpha_j + (theta - theta') gamma_j` preserves observed summary statistics; point identification always requires explicit restrictions on `alpha`.
2. **OBL-02 — Unknown sample overlap**: Absent verified cohort disjointness or cross-trait covariance provenance, estimation-error correlation remains unidentified (`ENT304`).
3. **OBL-03 — Weak conditional MVMR strength**: Strong marginal `F` statistics do not establish conditional separability across correlated exposures (`ENT312`).
4. **OBL-04 — Reference LD mismatch**: External LD panels may diverge from study-specific LD due to ancestry, sample size, or imputation differences.
5. **OBL-05 — Colocalization vs. mediation**: Shared genetic signals (`SuSiE-coloc`, `HyPrColoc`) do not establish causal direction or mediation (`ENT316`).
6. **OBL-06 — Molecular proxy vs. pharmacological intervention**: Genetic perturbation of molecular abundance is not equivalent to an acute pharmacological intervention (`ENT317`, `ENT318`).
7. **OBL-07 — Rank preservation in nonlinear MR**: Doubly-ranked stratification can remain biased under genetic effect modification (`G x E`) (`ENT322`, `ENT323`).
8. **OBL-08 — Temporal resolution**: Smooth functional curves do not establish identifiability of narrow developmental windows when genetic trajectories span a low-dimensional subspace (`ENT325`).
9. **OBL-09 — Residual within-family bias**: Within-sibship MR reduces population confounding but does not eliminate horizontal pleiotropy, sibling spillover, or family selection (`ENT327`).
10. **OBL-10 — Reference backend parity**: Contemporary methods (MR-cML, CAUSE, MR-APSS, MRAID, MRBEE, cisMR-cML, MR-link-2, METEOR, MR^2, MrDAG, FA-MFMR, MR-DoC2) require version-locked reference execution before declaring `REFERENCE_EQUIVALENT`.

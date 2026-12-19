---
document_id: DOC-ENG-CELL
title: ENTER-CELL Engine Guide
document_type: engine_guide
component: enter-cell
component_id: ENG-CELL
status: active
---

# ENTER-CELL (`enter_cell`, v0.1.0)

`enter-cell` provides donor-aware single-cell and pseudobulk statistical inference under ENTER-SIS 4.0 (`BAR_INCREMENT = 0`).

## Key Capabilities

- **Cluster-Robust Variance Estimation (`enter_cell.inference.donor_clustered_ols`)**: Explicitly distinguishes `CR0`, `CR1`, `CR1S`, and genuine Bell–McCaffrey bias-reduced `CR2` using cluster leverage matrices $(I - H_{gg})^{-1/2}$, reporting independent donor counts (`n_independent_donors`) separately from cell or pseudobulk row counts.
- **Paired Donor Contrasts (`paired_donor_contrast`)**: Computes direct within-donor contrasts $\Delta_d = S_{d,A} - S_{d,B}$ instead of comparing unpaired group t-statistics.
- **Gene Universe Certificates (`compute_gene_universe_certificate`)**: Reports unweighted and weighted coverage $C_w$ alongside explicit scoring method identities (`SCDRS_REFERENCE`, `ENTER_CELL_SCDRS_COMPATIBLE`, `ENTER_PB_MATCHED_SCORE`, `CURATED_PROGRAM_ENRICHMENT`).
- **Genomic Locus Leave-Out (`leave_one_locus_out_genes`)**: Drops entire LD/genomic windows rather than single genes.

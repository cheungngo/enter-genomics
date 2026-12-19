<!-- Standardized ENTER-Genomics Package Identity Block -->
```yaml
component_id: ENG-LDSC
display_name: ENTER-LDSC
distribution_name: enter-ldsc
python_namespace: enter_ldsc
documented_version: "3.0.0"
repository_path: packages/enter-ldsc
component_type: scientific_engine
implementation_status: IMPLEMENTED
verification_status: TESTED
```

## Monorepo & ENTER-SIS 3.0 Integration

- **Platform entry point:** [Root README](../../README.md) · [Engine Guide](../../docs/engines/enter-ldsc.md) · [Agent Instructions](../../AGENTS.md)
- **Public interface inventory:** Verified exports for `enter_ldsc` are indexed in `docs/catalog/public-api.json` and summarized in [docs/reference/python-api.md](../../docs/reference/python-api.md).
- **Standing invariants:** Preserves `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`), `ADR-005` experimental quarantine (`INV-011`), and `python -O` scientific guards (`INV-012`).
- **Interpretation boundaries:** Follow `DISC-001`–`DISC-008` ([docs/governance/interpretation-boundaries.md](../../docs/governance/interpretation-boundaries.md)). Software execution does not independently establish empirical or clinical validation.

---

# Enter-LDSC v3.0.0 (ENTER-SIS 2.0)

**Audited, floor-free Linkage Disequilibrium Score Regression (`h2`, `rg`, Genomic SEM `S/V`, bounded-memory LD, survival AFT-LDSC+, pair-LD LDSPEC+, partitioned pleiotropy PHBC/J-PEP, and ENTER-SIS 2.0 annotation-aware stratified LDSC, matched-null calibration, leave-one-LD-block-out sensitivity, GWAS overlap auditing, and chromosome X/PAR scope handling) with deterministic Merkle provenance and epistemic governance.**

## Key Scientific & Engineering Capabilities

- **ENTER-SIS 2.0 Annotation & Enrichment Suite (v3.0.0 — LDSC-01..LDSC-09):**
  - **Enrichment Engine & Binning Separation (`enter_ldsc/enrichment_engines.py`):** Explicitly separates `CIS_WINDOW_CHI2`, `LD_AWARE_COMPETITIVE`, and `STRATIFIED_LDSC` (ESI-011) and distinguishes `PHYSICAL_BIN_BALANCED_CHI2` (`pos // 10_000`) from `EMPIRICAL_LD_BLOCK_ENRICHMENT`, `REFERENCE_LD_WEIGHTED_ENRICHMENT`, and `ANNOTATION_LDSC` (ESI-010, E103-19). Certifies LD backend execution only when LD data are read and validated.
  - **Annotation Contract & Genuine Stratified LDSC (`enter_ldsc/stratified.py`):** Enforces `AnnotationDefinition` provenance and implements $E[\chi_j^2] = 1 + Na + N\sum_c \tau_c \ell(j, c)$ with $\ell(j, c) = \sum_k a_c(k) r_{jk}^2$, delete-one-block jackknife SEs, overlap-aware $h^2_c$, and small-annotation identifiability gates (`INSUFFICIENT_EFFECTIVE_LD_BLOCKS`, `ANNOTATION_EFFECT_UNIDENTIFIABLE`).
  - **Genome-Wide Matched Nulls, Disagreement & Leave-One-Out (`enter_ldsc/null_and_influence.py`):** `MatchedNullAudit` with eligibility accounting, match-distance distribution, replacement policies, effective null diversity, and extrapolation warnings (E103-20); `NullModelComparison` disagreement classifier; and leave-one-out sensitivity separating `LEAVE_ONE_GENE_OUT`, `LEAVE_ONE_GENOMIC_REGION_OUT`, and `LEAVE_ONE_LD_BLOCK_OUT` (E103-21).
  - **GWAS Replication Gateway & Chromosome X / PAR Scope (`enter_ldsc/replication_and_chrx.py`):** `ReplicationGateway` validating cohort overlap (e.g., detecting FinnGen inside `GCST90244787`, E103-22) and distinguishing `INDEPENDENT_REPLICATION`, `OVERLAPPING_COHORT_CONFIRMATION`, `EXTERNAL_CONSISTENCY`, `UNKNOWN_OVERLAP`, `SOURCE_UNAVAILABLE`, and `NOT_RUN`; plus `ChromosomeDomainScope` separating all six chrX/PAR/coordinate missingness states without inferring PAR1 from chromosome alone.
- **Classical & CBIIT-Compatible LDSC (`enter_ldsc/regress/segmented_ims.py`):**
  - Default two-step WLS (`two_step_threshold=30.0`), separate regression vs. weighting LD scores (`weight_ld_scores`), chromosome-aware delete-block jackknife, and unclipped ratio-jackknife `rg` with full $q \times q$ Genomic SEM sampling covariance $V$.
- **Signed Allele Harmonization, Floor-Free Numerics & Bounded-Memory LD:**
  - Mandatory signed alignment (`enter_ldsc/io/harmonize.py`), QR/SVD WLS without synthetic variance floors (`enter_ldsc/numerics/wls.py`), SUMMIT+ random-projection LD (`enter_ldsc/ld/summit_rp.py`), AFT-LDSC+ (`enter_ldsc/survival/aft_chrono.py`), LDSPEC+ (`enter_ldsc/pair/ldspec_cancel.py`), and PHBC/J-PEP (`enter_ldsc/pleiotropy/phbc_jpep.py`).
- **Epistemic Governance & Deterministic Provenance (`enter_ldsc/governance/`):**
  - Standing epistemic locks: **`BAR_INCREMENT = 0`** and **$\perp_{\text{MISS}} \neq 0.0$** with zero AST lint violations.

## Quickstart

```bash
pip install -e ".[dev]"

# Environment & dependency diagnostics
enter-ldsc doctor

# ENTER-SIS 2.0 audit & comparison CLI commands (Section 14.2)
enter-ldsc audit-annotations study_annotations.json
enter-ldsc validate-reference ld_reference.json
enter-ldsc audit-null null_results.json
enter-ldsc audit-overlap replication_study.json
enter-ldsc compare-engines engine_runs.json

# Run classical two-step LDSC h2 or harmonized cross-trait rg
enter-ldsc h2 --sumstats trait1.sumstats.gz --ld eur_w_ld_chr.l2.ldscore.gz --m-file eur_w_ld_chr.l2.M
enter-ldsc rg --sumstats1 trait1.sumstats.gz --sumstats2 trait2.sumstats.gz --ld eur_w_ld_chr.l2.ldscore.gz

# Governance & release-readiness verification
enter-ldsc lint enter_ldsc
enter-ldsc truth-table
enter-ldsc verify-controls --calibrate
enter-ldsc readiness
```

## Testing & Benchmarks

```bash
pytest -q tests
python benchmarks/run_phase_benchmarks.py --quick
```


## ENTER-SHIELD Experimental Namespace
- `enter_ldsc.experimental.spectator_lava` (`SHIELD-R1: Spectator-LAVA`, ADR-005 quarantined, `BAR_INCREMENT = 0`).

## External scientific validation

External validation obligations and non-collapsed `V1`–`V5` status for `enter-ldsc` are documented in [`docs/validation/engines/enter-ldsc.md`](../../docs/validation/engines/enter-ldsc.md) and the root [Scientific Validation Status Dashboard](../../docs/validation/validation-status.md). Registered study coverage is not a blanket pass (`BAR_INCREMENT = 0`).
## Scientific validation and interpretation boundaries

This package (`enter-ldsc` `3.0.0`, Engine ID `ENG-LDSC`) is part of the `ENTER-Genomics 0.4.0` (`ENTER-SIS 4.0`) platform. Scientific validation is capability-specific, revision-scoped, and evaluated externally through **[ENTER-VALIDATE](https://github.com/cheungngo/enter-validate)** (`2.0.0 @ 4d9f5b2ef2`, target revision status `TARGET_REVISION_UNVERIFIED`).

- **Registered ENTER-VALIDATE studies:** `EV-301, EV-401, EV-402`
- **Critical boundary:** LD-score regression estimates depend on reference panel ancestry match and sample-overlap assumptions; heritability is not causal mechanism.
- **Standing policies:** `BAR_INCREMENT = 0`, `MISS != 0.0`, clinical validation `NOT_ESTABLISHED`. Package availability and passing unit tests do not independently establish empirical reliability (`V2`), statistical identification (`V3`), or external reproducibility (`V4`).
- **References:** [`docs/engines/enter-ldsc.md`](../../docs/engines/enter-ldsc.md) · [`docs/validation/engines/enter-ldsc.md`](../../docs/validation/engines/enter-ldsc.md) · [`docs/evidence/capability-evidence-matrix.md`](../../docs/evidence/capability-evidence-matrix.md) · [`docs/known-limitations.md`](../../docs/known-limitations.md)

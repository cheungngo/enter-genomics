# ENTER-Genomics

Unified computational genomics, causal identification, multi-omic evidence integration and scientific governance.

`ENTER-Genomics` consolidates seven ENTER scientific engines within one reproducible, identification-aware monorepo under the **ENTER-SIS 3.0** interface architecture.

## Scientific engines

| Engine | Imported Version | Package Path | Domain |
|---|---:|---|---|
| **ENTER-Core** | `2.1.0` | `packages/enter-core` | Statistical kernels, typed missingness, and scientific contracts |
| **ENTER-LDSC** | `3.0.0` | `packages/enter-ldsc` | Genetic architecture, heritability, genetic correlation, and enrichment |
| **ENTER-MAGMA** | `3.0.0` | `packages/enter-magma` | Gene association, variant-to-gene mapping, and pathway analysis |
| **ENTER-TWAS** | `3.1.0` | `packages/enter-twas` | Molecular prediction, TWAS, and fine-mapping |
| **ENTER-COLOC** | `3.1.0` | `packages/enter-coloc` | Dense-locus genetic signal sharing and colocalization |
| **ENTER-MR** | `1.0.0` | `packages/enter-mr` | Causal identification and instrumental-variable inference |
| **CGR-Enter** | `8.1.0` | `packages/cgr-enter` | Biological-context evidence integration and fail-closed adjudication |
| **ENTER-Genomics** | `0.1.0` | `src/enter_genomics` | Unified orchestration, seven-ledger governance, and offline Scientific Companion |

## Scientific discipline

ENTER-Genomics distinguishes:

- genetic association from causal identification;
- gene association from molecular mechanism;
- molecular prediction weights from marginal QTL effects;
- shared genetic signals from causal mediation;
- numerical estimation from statistical identification;
- estimator agreement from independent replication;
- computational consistency from empirical confirmation;
- computational evidence from clinical evidence.

## Standing invariants

- `BAR_INCREMENT = 0`
- `MISS != 0.0` (no silent zero imputation)
- No silent synthetic substitution when empirical paths are missing
- No unrecorded computational fallback or unsupported method identity
- No fabricated independent replication (`N_analysis_methods != N_independent_datasets`)
- No automatic causal or clinical promotion
- Every result carries traceable provenance and execution witnesses
- Experimental research is quarantined (`ADR-005`) and non-promotable by default
- All scientific guards remain active under `python -O`

## Installation

### Local development workspace (recommended)

```bash
git clone https://github.com/cheungngo/enter-genomics.git
cd enter-genomics

# Install root umbrella + all 7 workspace engines in editable mode:
pip install -e . -e packages/enter-core -e packages/enter-ldsc -e packages/enter-magma     -e packages/enter-twas -e packages/enter-coloc -e packages/enter-mr -e packages/cgr-enter

# Or with uv workspaces:
uv sync --all-packages
```

All seven legacy Python namespaces (`enter_core`, `enter_ldsc`, `enter_magma`, `enter_twas`, `enter_coloc`, `enter_mr`, `cgr_enter`) remain preserved alongside the unified `enter_genomics` API.

## Quick start

```bash
enter-genomics doctor
enter-genomics registry verify
enter-genomics validate studies/synthetic_end_to_end/study.json
enter-genomics plan studies/synthetic_end_to_end/study.json
enter-genomics run studies/synthetic_end_to_end/study.json --out results/demo
enter-genomics verify-ledger results/demo
enter-genomics report results/demo --mode grounded --offline
```

## Scientific verification

```bash
enter-genomics verify-gates --all
enter-genomics lint-ast src/
enter-genomics benchmark --profile 103e
pytest tests/
python -O -m pytest tests/
```

## Preserving full upstream Git history

To attach the full non-squashed commit ancestry of all seven upstream repositories on GitHub into this monorepo, run:

```bash
bash tools/migration/import_git_histories.sh
```

## License & Citation

Released under the MIT License (see `LICENSE` and `THIRD_PARTY_NOTICES.md`). See `CITATION.cff` for citation metadata.

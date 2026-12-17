# ENTER-Genomics

Unified computational genomics, causal identification, multi-omic evidence integration and scientific governance.

`ENTER-Genomics` consolidates seven ENTER scientific engines within one reproducible, identification-aware monorepo under the **ENTER-SIS 3.0** interface architecture.

## Capability maturity (v0.1.1)

| Capability | Implementation | Verification | Release status |
|---|---|---|---|
| Workspace installation | Implemented (`pip -e` / `uv`) | Verified in CI | Active |
| Synthetic demonstration (`synthetic_validation`) | Implemented with explicit synthetic banner | Verified by regression & replay suite | Experimental (non-empirical) |
| Empirical orchestration (`empirical`) | Explicitly refused until independent review | Verified by `REG-002` | Unsupported until reviewed |
| Immutable reproducibility bundles | Implemented (V1–V10 verifier) | Verified by `REG-011`–`REG-013` | Active |
| Strict numerical replay | Implemented (requires V1–V10 + plan digest match) | Verified by `REG-014` | Active (synthetic profiles) |
| Evidence-backed Release Gates A–P | Implemented (`--evidence` / `--bundle`) | Verified by `REG-015` | Active (`NOT_RUN` never passes) |
| Benchmark CLI (`list`, `inspect`, `run`, `verify`) | Implemented with runtime & memory telemetry | Verified by `REG-023` | Active (synthetic smoke) |
| Offline Scientific Companion (derived reports) | Implemented (immutable bundle preserved) | Verified by `REG-019` / `REG-030` | Active |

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
| **ENTER-Genomics** | `0.1.1` | `src/enter_genomics` | Unified orchestration, seven-ledger governance, and offline Scientific Companion |

## Standing invariants

- `BAR_INCREMENT = 0`
- `MISS != 0.0` (no silent zero imputation)
- Execution mode (`synthetic_validation` vs `empirical`) is mandatory and explicit; no silent synthetic substitution
- Empirical orchestration is refused fail-closed until independently reviewed
- Execution plans are deeply immutable (`MappingProxyType` / `tuple`) and digest-verified prior to execution
- No fabricated independent replication (`N_analysis_methods != N_independent_datasets`)
- No automatic causal or clinical promotion; synthetic outputs carry a mandatory non-empirical banner
- Verified reproducibility bundles are immutable after finalization; regenerated reports write to `derived/reports/`
- All scientific guards remain active under `python -O`

## Installation

```bash
git clone https://github.com/cheungngo/enter-genomics.git
cd enter-genomics

pip install -e '.[dev]' -e packages/enter-core -e packages/enter-ldsc -e packages/enter-magma \
    -e packages/enter-twas -e packages/enter-coloc -e packages/enter-mr -e packages/cgr-enter
```

## Quick start

```bash
enter-genomics doctor
enter-genomics registry verify
enter-genomics validate studies/synthetic_end_to_end/study.json
enter-genomics plan studies/synthetic_end_to_end/study.json
enter-genomics run studies/synthetic_end_to_end/study.json --out results/demo
enter-genomics verify-ledger results/demo
enter-genomics report results/demo --mode grounded --offline
enter-genomics replay results/demo --out results/demo_replay
```

## CLI exit-code contract

| Exit code | Meaning |
|---:|---|
| `0` | Successful operation |
| `1` | General execution failure |
| `2` | Invalid arguments |
| `3` | Invalid manifest or unsupported configuration |
| `4` | Missing dependency or unavailable capability |
| `5` | Verification failure (bundle, registry, AST, or replay) |
| `6` | Governance refusal (e.g., disabled empirical mode) |
| `7` | Incomplete execution |
| `8` | Incompatible schema or version |
| `9` | Release gate failure (`verify-gates --strict`) |

## Scientific verification

```bash
enter-genomics verify-gates --all --bundle results/demo
enter-genomics lint-ast src/
enter-genomics benchmark list
enter-genomics benchmark run --profile smoke
pytest tests/
python -O -m pytest tests/
```

## License & Citation

Released under the MIT License (see `LICENSE` and `THIRD_PARTY_NOTICES.md`). See `CITATION.cff` for citation metadata.

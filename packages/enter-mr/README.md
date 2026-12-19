<!-- Standardized ENTER-Genomics Package Identity Block -->
```yaml
component_id: ENG-MR
display_name: ENTER-MR
distribution_name: enter-mr
python_namespace: enter_mr
documented_version: "1.0.0"
repository_path: packages/enter-mr
component_type: scientific_engine
implementation_status: IMPLEMENTED
verification_status: TESTED
```

## Monorepo & ENTER-SIS 3.0 Integration

- **Platform entry point:** [Root README](../../README.md) · [Engine Guide](../../docs/engines/enter-mr.md) · [Agent Instructions](../../AGENTS.md)
- **Public interface inventory:** Verified exports for `enter_mr` are indexed in `docs/catalog/public-api.json` and summarized in [docs/reference/python-api.md](../../docs/reference/python-api.md).
- **Standing invariants:** Preserves `BAR_INCREMENT = 0` (`INV-001`), `MISS != 0.0` (`INV-002`), `ADR-005` experimental quarantine (`INV-011`), and `python -O` scientific guards (`INV-012`).
- **Interpretation boundaries:** Follow `DISC-001`–`DISC-008` ([docs/governance/interpretation-boundaries.md](../../docs/governance/interpretation-boundaries.md)). Software execution does not independently establish empirical or clinical validation.

---

# enter-mr

Identification-aware Mendelian randomization and instrumental-variable inference for the ENTER computational genomics ecosystem (`v1.0.0`).

ENTER-MR separates numerical causal estimation from causal identification, statistical validation, and independent empirical support.

## Scientific architecture

The package distinguishes:

- genetic association from instrument validity;
- numerical rank from statistical identification;
- strong marginal instruments from conditional strength;
- point estimation from confidence-set inference;
- unavailable effects from estimated zero effects;
- statistical sensitivity from confidence guarantees;
- reference implementation from reference equivalence;
- computational reproduction from independent replication;
- molecular genetic proxies from pharmacological interventions;
- documentary mathematical inspiration from established guarantees.

## Standing invariants

- `BAR_INCREMENT = 0`
- `MISS != 0.0`
- Empirical studies never silently execute synthetic fixtures (`MR-405`).
- Every requested estimator carries an explicit execution witness (`MR-413`).
- Every result preserves its own inferential quantities—never borrowing another estimator's confidence set or assumptions (`MR-406`).
- Every covariance assumption has recorded provenance (`MR-407`).
- Every causal interpretation declares its identification assumptions (`MR-426`).
- Every unexecuted release gate remains explicitly unverified (`MR-403`).
- Every unresolved scientific obligation remains visible (`MR-451`, `MR-453`).
- Unbounded confidence sets are preserved.
- Experimental results are nonpromotable by default.
- Multiple estimators do not create independent empirical evidence (`MR-465`, `MR-466`).

## Installation

Standalone (NumPy + SciPy only, canonical JSON manifests):

```bash
pip install .
```

Optional extras:

```bash
pip install ".[yaml]"   # Full YAML 1.1 manifest support (PyYAML)
pip install ".[core]"   # Live enter-core delegation
pip install ".[stack]"  # Seven-repository ENTER ecosystem
pip install ".[dev]"    # Development and test tooling
```

## Quickstart CLI

```bash
enter-mr doctor --probe
enter-mr capabilities --json
enter-mr validate examples/empirical_study.json
enter-mr plan examples/empirical_study.json
enter-mr run examples/empirical_study.json --out results_empirical/
enter-mr verify-ledger results_empirical/
enter-mr replay results_empirical/ --mode numerical
enter-mr compare results_baseline/ results_candidate/
enter-mr calibrate --scenario SIM-001 --reps 1000 --out artifacts/calibration/
enter-mr verify-gates --all --calibration-artifact artifacts/calibration/result.json --bundle results_empirical/
enter-mr lint-ast src/enter_mr
enter-mr lint-claims results_empirical/
```

## Scientific objective

ENTER-MR returns a scientifically informative non-identification result even when numerical estimation succeeds.

## External scientific validation

External validation obligations and non-collapsed `V1`–`V5` status for `enter-mr` are documented in [`docs/validation/engines/enter-mr.md`](../../docs/validation/engines/enter-mr.md) and the root [Scientific Validation Status Dashboard](../../docs/validation/validation-status.md). Registered study coverage is not a blanket pass (`BAR_INCREMENT = 0`).
## Scientific validation and interpretation boundaries

This package (`enter-mr` `1.0.0`, Engine ID `ENG-MR`) is part of the `ENTER-Genomics 0.4.0` (`ENTER-SIS 4.0`) platform. Scientific validation is capability-specific, revision-scoped, and evaluated externally through **[ENTER-VALIDATE](https://github.com/cheungngo/enter-validate)** (`2.0.0 @ 4d9f5b2ef2`, target revision status `TARGET_REVISION_UNVERIFIED`).

- **Registered ENTER-VALIDATE studies:** `EV-401, EV-402, EV-403`
- **Critical boundary:** Causal point identification requires untestable exclusion-restriction and no-horizontal-pleiotropy assumptions; numerical convergence is not identification.
- **Standing policies:** `BAR_INCREMENT = 0`, `MISS != 0.0`, clinical validation `NOT_ESTABLISHED`. Package availability and passing unit tests do not independently establish empirical reliability (`V2`), statistical identification (`V3`), or external reproducibility (`V4`).
- **References:** [`docs/engines/enter-mr.md`](../../docs/engines/enter-mr.md) · [`docs/validation/engines/enter-mr.md`](../../docs/validation/engines/enter-mr.md) · [`docs/evidence/capability-evidence-matrix.md`](../../docs/evidence/capability-evidence-matrix.md) · [`docs/known-limitations.md`](../../docs/known-limitations.md)

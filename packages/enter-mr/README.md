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

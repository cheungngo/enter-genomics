# ENTER-FMAP Scientific Scope

## Purpose

ENTER-FMAP is research software infrastructure designed to separate **what a statistical fine-mapping model estimates** from **what the available observations actually identify**, making uncertainty, partial identification, numerical reliability, calibration scope, and verification limitations explicit machine-readable outputs.

## What ENTER-FMAP v0.1.0 Establishes

- Typed, schema-validated representations for evidence bundles, missingness witnesses, numerical assessments, observational equivalence/fibres, calibration metadata, claim certificates, and provenance records.
- Explicit runtime enforcement of scientific governance invariants (`FMAP-INV-001` through `FMAP-INV-025`) that remain active under `python -O`.
- Abstract mathematical verification on non-biological fixtures for exact observational equivalence, non-transitive approximate similarity, rank-deficient PSD representations, duplicate-evidence non-inflation, and experimental quarantine.
- Auditable lineage tracking for the 29 Enter Calculus Companion manuscript references (`registries/manuscripts.toml`).

## What ENTER-FMAP v0.1.0 Does NOT Establish

- It does **not** ship validated or novel genomic fine-mapping estimators (`Fibre-SuSiE`, `Quarantine-SuSiE`, `Heralded-cTWAS` are registered research programs marked `EXPERIMENTAL`, `THEORY_INCOMPLETE`, `NOT_EMPIRICALLY_VALIDATED`, and `NON_PROMOTABLE`).
- It does **not** promote posterior inclusion probabilities (PIPs) to statistical identification, nor credible sets to frequentist confidence sets.
- It does **not** perform causal promotion, biological confirmation, or clinical recommendation.
- It does **not** inherit mathematical proofs from Enter Calculus Companion manuscripts into statistical genomics (`FMAP-INV-011`, `FMAP-INV-025`).
- It does **not** claim Lean 4 kernel verification of Python implementations.

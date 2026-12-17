# Changelog

## 1.0.0 (2026-12-17)

Implements the **ENTER-MR Repository Improvement Plan v2.0** (`MR-400`–`MR-474`):

- **MR-400**: Froze v0.1.0 audit baseline in `artifacts/baseline/`.
- **MR-401 / MR-418**: Reconciled `enter-magma` candidate compatibility floor (`1.0.0`), added `SiblingParticipationStatus`, and updated `compatibility.toml` with ENTER-SIS 2.1 candidate metadata.
- **MR-402**: Replaced `Host-C-Measure-A` documentary terminology with neutral `Imported-Datum-Measure-A` (`ENTER-IMPORTED-DATUM-001`).
- **MR-403 / MR-404 / MR-414 / MR-415 / MR-421 / MR-429**: Reconstructed Gates A–J with honest `GateRollup`, `--strict` exit policy, artifact-backed Gate E and Gate F recomputation, profile-aware Gate H probes, non-empty-source Gate I, and real bundle verification for Gate J.
- **MR-405**: Prohibited silent synthetic substitution in empirical studies; added `StudyMode` and empirical JSON/CSV/TSV loader (`examples/empirical_study.json`).
- **MR-406**: Built isolated `convert_cml_to_mr_result` eliminating IVW confidence-set/assumption contamination and `uncertainty -> p_value` misuse.
- **MR-407**: Added `CovarianceOrigin`, `UnknownOverlapPolicy`, and `residual_variance(theta)`.
- **MR-408**: Compiled authoritative `ExecutionPlan` from `StudyManifest` and hardened standalone YAML-subset parsing.
- **MR-409**: Implemented 3-tier bundle verification (J1 Structural, J2 Exact Checksum Coverage, J3 Scientific Completeness) and v2 bundle manifest.
- **MR-410**: Implemented genuine numerical `replay_study_bundle` (`ReplayStatus`) separated from provenance inspection (`inspect`).
- **MR-411 / MR-412 / MR-420**: Added GitHub Actions CI workflows (`ci.yml`, `optimized-python.yml`, `calibration.yml`, `release.yml`), removed empty no-op extras, and published `EXTRA_STATUS_REGISTRY`.
- **MR-413 / MR-419 / MR-422**: Guaranteed execution witnesses for every requested estimator, registered `debiased_ivw`, and added `MethodValidationRecord` (`V0`–`V6`).
- **MR-417 / MR-461 / MR-463**: Published `docs/LINTER_COVERAGE.md` and `schemas/linter-rule-registry.json`, added invalid-to-valid AST guards, and added Markdown prose claim screening.
- **MR-425 / MR-430 / MR-431 / MR-472**: Completed all 48 distinct simulation scenarios (`SIM-001`–`SIM-048`), deterministic hierarchical RNG streams, and full calibration artifact metrics.
- **MR-426 / MR-427 / MR-428**: Added method-indexed `MethodAssumptionRegistry`, typed `DiagnosticStatus`, and registered `HypothesisFamily`.
- **MR-432 / MR-433 / MR-437**: Added `CausalIdentificationCertificate`, `check_contrast_identifiability`, and constructive `EquivalenceWitness`.
- **MR-450 / MR-451 / MR-452 / MR-453 / MR-464**: Upgraded Scientific Companion v2 (16 offline sections, Grounded/Develop/Plain, pure-SVG charts), `IdentificationClosureLedger`, `CausalObligation` register, and item-level STROBE-MR crosswalk.
- **MR-465 / MR-466 / MR-474**: Upgraded `EvidenceIndependenceLedger` with `PrimaryEvidenceIdentity` content-hash deduplication and added structured `compare` (`DeltaKind`).
- **Tests**: Added 40-test metamorphic suite (`M01`–`M40`), MR-cML isolation suite, and negative-control suite.

## 0.1.0 (2026-12-16)

- Initial identification-aware ENTER-MR release with Stage 0–9 modules and 27 unit tests.

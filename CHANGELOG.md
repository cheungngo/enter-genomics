# Changelog

## [0.1.0] - 2026-12-17
### Added
- Consolidated all seven ENTER repositories (`enter-core 2.1.0`, `enter-ldsc 3.0.0`, `enter-magma 3.0.0`, `enter-twas 3.1.0`, `enter-coloc 3.1.0`, `enter-mr 1.0.0`, `cgr-enter 8.1.0`) into the `enter-genomics` Option-C/Option-B hybrid monorepo.
- Generated Phase 0 immutable migration baselines and SHA-256 source manifests in `migration/baseline/`.
- Implemented ENTER-SIS 3.0 core contracts (`Lifted`/`MissingWitness`, `ScientificResultV3`, `CanonicalVariant`, `VariantUniverse`, `MatrixCertificate`, typed cross-engine exchanges).
- Implemented unified Study Manifest v1, DAG workflow executor, deterministic named RNG streams, content-addressed cache keys, and EG-030 reproducibility bundles with SHA-256 checksums and numerical replay.
- Implemented seven coordinated ledgers (L1–L7), 12 independent evidence axes, 14-category contradiction engine, evidence-backed Platform Gates A–P, ADR-005 experimental quarantine, offline 24-section Scientific Companion, unified `enter-genomics` CLI, and 30 platform metamorphic tests (`EG-MT-001`–`EG-MT-030`).

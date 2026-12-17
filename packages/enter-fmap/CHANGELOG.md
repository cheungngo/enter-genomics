# Changelog

All notable changes to `enter-fmap` are documented in this file.

## [0.1.0] - 2026-12-17

### Added
- Initial `enter-fmap` research infrastructure package integrated under `packages/enter-fmap` inside `enter-genomics`.
- Core typed contracts (`MethodIdentity`, `MissingWitness`, `EvidenceBundle`, `NumericalAssessment`, `IdentificationAssessment`, `CalibrationAssessment`, `ClaimCertificate`, `GovernanceDecision`, `ExecutionWitness`, `ProvenanceRecord`, `VerificationReport`) with explicit runtime guards active under `python -O`.
- Abstract observational equivalence and fibre analysis (`partition_exact_equivalence`, `assess_approximate_similarity`, `assess_target_identification`).
- Matrix representation reliability diagnostics (`assess_matrix_representation`) separating rank deficiency from invalidity and numerical repair from scientific compatibility.
- Claim-specific verification (`verify_claim_certificate`, `verify_bundle`) and independent-evidence deduplication (`count_independent_evidence`).
- Complete registries (`invariants.toml` with `FMAP-INV-001`..`025`, `manuscripts.toml` with all 29 Enter Calculus Companion references, `methods.toml`, `capabilities.toml`, `limitations.toml`, `decisions.toml`, `proof_obligations.toml`), JSON Schemas (`schemas/*-v1.schema.json`), ADRs (`docs/adr/`), research program specifications (`research/`), abstract examples (`examples/`), and deterministic JSON catalogs (`docs/catalog/`).
- Quarantined `enter_fmap.experimental` namespace housing `FMAP-R1` (Fibre-SuSiE), `FMAP-R2` (Quarantine-SuSiE), `FMAP-R3` (Heralded-cTWAS), and `FMAP-R4` (ENTER-Cert) descriptors without re-exporting them under the stable root namespace.
- Offline CLI (`enter-fmap`) supporting `doctor`, `version`, `capabilities`, `registry`, `validate`, `inspect`, `verify`, `report`, and `verify-gates`.
- Optional `enter-core` and `enter-genomics` ENTER-SIS 3.0 compatibility adapters.

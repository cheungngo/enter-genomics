---
document_id: DOC-PKG-FMAP
title: ENTER-FMAP
document_type: package_readme
component: enter-fmap
component_id: ENG-FMAP
status: active
---

# ENTER-FMAP

ENTER-FMAP is an experimental statistical research framework for fine-mapping evidence representation, partial identification, numerical reliability, uncertainty assessment, and scientific governance.

The project investigates the distinction between what a statistical model estimates and what the available observations identify.

ENTER-FMAP is developed as an independent package (`packages/enter-fmap`) targeting compatibility with [ENTER-Genomics](https://github.com/cheungngo/enter-genomics) and the ENTER-SIS 3.0 interface architecture.

## Quick Facts

| Property | Value |
|---|---|
| Distribution | `enter-fmap` |
| Python namespace | `enter_fmap` |
| CLI executable | `enter-fmap` |
| Current version | `0.1.0` |
| Interface target | ENTER-SIS 3.0 compatibility target |
| Standing invariant | `BAR_INCREMENT = 0` |
| Scientific status | Research software infrastructure; experimental methods non-promotable by default |
| License | MIT |

## Research Programs

- **FMAP-R1 — Fibre-SuSiE:** Observation-fibre-aware partial identification.
- **FMAP-R2 — Quarantine-SuSiE:** Numerical integrity, background heterogeneity, and cancellation-aware assessment.
- **FMAP-R3 — Heralded-cTWAS:** Missingness-honest and equivalence-aware molecular evidence interpretation.
- **FMAP-R4 — ENTER-Cert:** Typed, claim-specific statistical evidence certification.

These names identify research programs registered under `enter_fmap.experimental` and `registries/methods.toml`. Their presence in this repository does not establish implementation completeness, mathematical correctness, empirical validation, or novelty.

## Standing Principles

- `BAR_INCREMENT = 0`
- Missingness is not zero (`MISS != 0.0`).
- Posterior probability is not identification.
- Numerical validity is not scientific validity.
- Credible-set probability is not automatic frequentist coverage.
- Computational evidence is not clinical evidence.
- Mathematical inspiration is not proof inheritance.
- Experimental results are non-promotable by default.
- All scientific guards remain active under `python -O`.

## Implementation Status (v0.1.0)

- **Implemented:** Core typed contracts (`enter_fmap.contracts`), abstract observational equivalence and non-transitive similarity diagnostics (`enter_fmap.identification`), matrix representation diagnostics (`enter_fmap.diagnostics`), claim-specific verification (`enter_fmap.certification`), governance and quarantine enforcement (`enter_fmap.governance`), provenance hashing and independent-evidence counting (`enter_fmap.provenance`), offline JSON/Markdown reporting (`enter_fmap.reporting`), optional `enter-core`/`enter-genomics` adapters (`enter_fmap.adapters`), TOML registry validation (`enter_fmap.registry`), JSON Schemas (`schemas/`), machine-readable catalogs (`docs/catalog/`), and the `enter-fmap` CLI.
- **Quarantined / Research Proposals Only:** `Fibre-SuSiE`, `Quarantine-SuSiE`, `Heralded-cTWAS`, and statistical guarantees of `ENTER-Cert` are not implemented as validated genomic estimators in v0.1.0.

## Installation

```bash
pip install -e packages/enter-fmap
# With development and test tools
pip install -e "packages/enter-fmap[dev,test]"
```

## Supported CLI Commands

```bash
enter-fmap doctor
enter-fmap version
enter-fmap capabilities --format json
enter-fmap registry list
enter-fmap registry inspect FMAP-INV-001
enter-fmap registry verify
enter-fmap validate examples/ambiguity/bundle.json
enter-fmap inspect examples/ambiguity/bundle.json
enter-fmap verify examples/ambiguity/bundle.json
enter-fmap report examples/ambiguity/bundle.json --mode grounded --offline
enter-fmap verify-gates --all
```

## Public Python API

Stable root exports (`enter_fmap`):

- `EvidenceBundle`, `EvidenceOrigin`, `MethodIdentity`, `MethodStatus`
- `MissingnessState`, `MissingWitness`
- `NumericalAssessment`, `MatrixPropertyStatus`
- `IdentificationAssessment`, `IdentificationStatus`, `EquivalenceKind`, `EquivalenceWitness`
- `CalibrationAssessment`, `CalibrationStatus`
- `ClaimCertificate`, `CertificationClass`, `Decision`, `ExecutionStatus`
- `GovernanceDecision`, `ExecutionWitness`, `ProvenanceRecord`, `VerificationReport`, `GateOutcome`

Experimental research descriptors live exclusively under `enter_fmap.experimental` and are never re-exported from the root namespace.

## Testing

```bash
pytest tests/
python -O -m pytest tests/
```

## LLM & Agent Documentation

See `AGENTS.md`, `llms.txt`, `SCIENTIFIC_SCOPE.md`, `GOVERNANCE.md`, and deterministic catalogs in `docs/catalog/`.

## License and Citation

Licensed under the MIT License (`LICENSE`). Citation metadata is provided in `CITATION.cff`.

## External scientific validation

External validation obligations and non-collapsed `V1`–`V5` status for `enter-fmap` are documented in [`docs/validation/engines/enter-fmap.md`](../../docs/validation/engines/enter-fmap.md) and the root [Scientific Validation Status Dashboard](../../docs/validation/validation-status.md). Registered study coverage is not a blanket pass (`BAR_INCREMENT = 0`).
## Scientific validation and interpretation boundaries

> **Experimental quarantine (ADR-005):** This package is quarantined for research and evaluation only; automatic scientific promotion is disabled.

This package (`enter-fmap` `0.1.0`, Engine ID `ENG-FMAP`) is part of the `ENTER-Genomics 0.4.0` (`ENTER-SIS 4.0`) platform. Scientific validation is capability-specific, revision-scoped, and evaluated externally through **[ENTER-VALIDATE](https://github.com/cheungngo/enter-validate)** (`2.0.0 @ 4d9f5b2ef2`, target revision status `TARGET_REVISION_UNVERIFIED`).

- **Registered ENTER-VALIDATE studies:** `EV-101, EV-102, EV-103, EV-104, EV-105, EV-106, EV-107, EV-108`
- **Critical boundary:** Quarantined under ADR-005. Fine-mapping credible sets remain sensitive to LD mismatch and observational equivalence.
- **Standing policies:** `BAR_INCREMENT = 0`, `MISS != 0.0`, clinical validation `NOT_ESTABLISHED`. Package availability and passing unit tests do not independently establish empirical reliability (`V2`), statistical identification (`V3`), or external reproducibility (`V4`).
- **References:** [`docs/engines/enter-fmap.md`](../../docs/engines/enter-fmap.md) · [`docs/validation/engines/enter-fmap.md`](../../docs/validation/engines/enter-fmap.md) · [`docs/evidence/capability-evidence-matrix.md`](../../docs/evidence/capability-evidence-matrix.md) · [`docs/known-limitations.md`](../../docs/known-limitations.md)

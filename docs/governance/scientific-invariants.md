---
document_id: GOV-INV-001
title: Standing Scientific Invariants
document_type: scientific_contract
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
related_invariants:
  - INV-001
  - INV-002
  - INV-003
  - INV-004
  - INV-005
  - INV-006
  - INV-007
  - INV-008
  - INV-009
  - INV-010
  - INV-011
  - INV-012
keywords:
  - invariants
  - BAR_INCREMENT
  - MISS
  - ADR-005
---
# Standing Scientific Invariants (`INV-001`–`INV-012`)

Machine-readable catalog: `docs/catalog/invariants.json`.

- **INV-001 (`BAR_INCREMENT = 0`):** Fixed integer constant across platform and engines (`src/enter_genomics/version.py`, `governance/policy.py`).
- **INV-002 (`MISS != 0.0`):** Typed missingness via `Lifted.missing(...)` with `MissingWitness`; numeric/boolean coercion raises `MissingnessViolationError`.
- **INV-003 (No silent synthetic substitution):** Empirical manifests with missing dataset files fail `validate_manifest`.
- **INV-004 (No unrecorded fallback):** Alternative estimators or approximations must be explicitly recorded in provenance.
- **INV-005 (No unsupported method identity):** Methods must match `registries/methods.json`.
- **INV-006 (No fabricated independent replication):** `N_analysis_methods != N_independent_datasets`.
- **INV-007 (No automatic causal promotion):** Association/estimation never auto-promotes to causal identification.
- **INV-008 (No automatic clinical promotion):** Computational outputs never auto-promote to clinical evidence.
- **INV-009 (Traceable provenance):** SHA-256 digests and package versions recorded in every bundle.
- **INV-010 (Execution witnesses):** Every task emits verifiable witness records checked by `verify-ledger`.
- **INV-011 (Experimental quarantine — `ADR-005`):** Experimental outputs are non-promotable by default.
- **INV-012 (Optimized Python guards):** No bare `assert` for scientific guards; all guards pass under `python -O`.


## ENTER-SHIELD Extension Invariants (`SHIELD-INV-001`–`SHIELD-INV-036`)

Preserving `INV-001` through `INV-012`, ENTER-SHIELD registers 36 additional domain invariants in `registries/research/shield/invariants.toml` covering matrix validity vs identity (`SHIELD-INV-001`–`008`), spectral truncation & local correlation denominators (`SHIELD-INV-009`–`014`), preflight adjudication (`SHIELD-INV-015`–`016`), network attribution (`SHIELD-INV-017`–`021`), directional prediction transfer & PRS-vs-TWAS isolation (`SHIELD-INV-022`–`029`), and empirical execution dispatch integrity (`SHIELD-INV-030`–`036`).

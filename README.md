# ENTER-Genomics

[![Platform Version](https://img.shields.io/badge/platform-0.4.0-0f172a)](#4-quick-facts)
[![Interface](https://img.shields.io/badge/architecture-ENTER--SIS%204.0-0d9488)](#9-architecture)
[![Python](https://img.shields.io/badge/python-%3E%3D3.11-1e40af)](#6-installation)
[![Validation Programme](https://img.shields.io/badge/ENTER--VALIDATE-established%20(2.0.0)-0f5e56)](#2-scientific-validation-status)
[![Target Revision](https://img.shields.io/badge/target%20revision-UNVERIFIED-b45309)](docs/validation/revision-compatibility.md)
[![Experimental Promotion](https://img.shields.io/badge/experimental%20promotion-DISABLED%20(ADR--005)-991b1b)](docs/governance/experimental-quarantine.md)
[![Clinical Validation](https://img.shields.io/badge/clinical%20validation-NOT%20ESTABLISHED-475569)](docs/known-limitations.md)
[![License](https://img.shields.io/badge/license-MIT-334155)](LICENSE)

## 1. Project overview

**ENTER-Genomics** (`cheungngo/enter-genomics`, platform version `0.4.0`) is a unified Python computational genomics research platform for statistical estimation, scientific identification, multi-omic evidence integration, seven-ledger scientific governance, and reproducible auditing.

The monorepo integrates **11 workspace packages** under `packages/`—seven core statistical genetics engines (`enter-core`, `enter-ldsc`, `enter-magma`, `enter-twas`, `enter-coloc`, `enter-mr`, `cgr-enter`), two quarantined experimental engines (`enter-fmap`, `enter-prs` under ADR-005), and two ENTER-SIS 4.0 multimodal extensions (`enter-cell`, `enter-spatial`)—behind a unified `enter_genomics` orchestration layer and **ENTER-DOCS 2.0** validation-aware scientific documentation.

## 2. Scientific validation status

ENTER-Genomics is evaluated through **[ENTER-VALIDATE](https://github.com/cheungngo/enter-validate)** (`cheungngo/enter-validate`, pinned snapshot `2.0.0 @ 4d9f5b2ef2`, locked in [`validation.lock.toml`](validation.lock.toml)), a separate falsification-first validation programme using open-access genomic datasets (`D01`–`D10`), independent reference calculations, preregistered acceptance criteria, and scientific governance challenges (`EV-404`).

The validation programme evaluates five independent dimensions that are **never collapsed into a single aggregate score**:

- **V1 — Computational correctness:** agreement with independent reference implementations and numerical contracts.
- **V2 — Empirical reliability:** behavior and calibration on eligible public genomic datasets.
- **V3 — Statistical identification:** whether the target scientific estimand is identifiable under stated assumptions.
- **V4 — External reproducibility:** independent reproduction beyond the original execution context.
- **V5 — Scientific governance:** prevention of unsupported causal, mechanistic, or clinical overclaiming.

### Validation status dashboard

| Validation indicator | Current documented position | Authoritative source |
|---|---|---|
| Validation programme | Established (`ENTER-VALIDATE 2.0.0`) | [Validation portal](docs/validation/index.md) |
| Pinned validation commit | `4d9f5b2ef2ce5531098372b3760517e6eb701e34` | [`validation.lock.toml`](validation.lock.toml) |
| Target revision verification | `TARGET_REVISION_UNVERIFIED` (`target.commit = null`) | [Revision compatibility](docs/validation/revision-compatibility.md) |
| Principal registered studies | `20` (`16` primary `EV-101`–`EV-304` + `4` integrated `EV-401`–`EV-404`) | [Study registry](docs/validation/studies/index.md) |
| Planned expansion studies | `10` (`EV-501`–`EV-510`) | [Validation roadmap](docs/validation/validation-roadmap.md) |
| Validation dimensions | `V1`–`V5` (aggregate score prohibited) | [Validation dimensions](docs/validation/validation-dimensions.md) |
| Validation programme gates | `VAL-01`–`VAL-16` (distinct from Platform Gates `A`–`P`) | [Validation gates](docs/validation/validation-gates.md) |
| Evidence hierarchy | `E0`–`E5` (`E5` clinical out of programme scope) | [Evidence hierarchy](docs/validation/evidence-hierarchy.md) |
| Public dataset registry | `D01`–`D10` (open-access only; synthetic data excluded) | [Public data policy](docs/validation/public-data-policy.md) |
| Governance challenges | `36` indexed in ENTER-VALIDATE 2.0 (`18` in historical 0.1.0 pilot; version-bound execution pending) | [Governance evidence](docs/validation/governance-evidence.md) |
| Empirical coverage | `INCOMPLETE` (`completed_empirical_studies = null`) | [Validation status](docs/validation/validation-status.md) |
| Independent reproducibility | `NOT_ESTABLISHED` platform-wide | [Independent reproduction](docs/validation/reports/independent-reproduction.md) |
| Experimental promotion | `DISABLED` (ADR-005 quarantine active) | [Experimental quarantine](docs/governance/experimental-quarantine.md) |
| Clinical validation | `NOT_ESTABLISHED` | [Known limitations](docs/known-limitations.md) |
| Evidentiary policy | `BAR_INCREMENT = 0` | [Scientific invariants](docs/governance/scientific-invariants.md) |

> **Important scientific qualification:** The existence of software implementations, passing software unit tests, preregistered validation studies, or governance checks does **not** establish blanket empirical validation. Validation applies only to the specific software revisions, capabilities, datasets, statistical assumptions, comparators, and claims explicitly supported by version-bound evidence. Clinical validity and clinical utility are not established. `BAR_INCREMENT = 0`.

## 3. What ENTER-Genomics can and cannot establish

| Scientific claim | Required evidence | Insufficient evidence |
|---|---|---|
| Method executed deterministically | Signed execution witness + SHA-256 bundle | Package installation alone |
| Numerical kernel matches specification | Independent reference comparison (`V1`) | Passing unit tests alone |
| Estimator behaves reliably on real data | Preregistered public-data evaluation (`V2`) | Synthetic demonstration |
| Target estimand is identified | Explicit identification proof or bounds (`V3`) | Numerical convergence or low p-value |
| Finding is independently reproduced | Independent cohort/dataset replication (`V4`) | Multiple methods on shared data (`N_analysis_methods != N_independent_datasets`) |
| Clinical validity or utility | Dedicated clinical validation (`E5`, out of scope) | Computational genomic evidence alone |

See [Scientific status](docs/scientific-status.md), [Evidence summary](docs/evidence-summary.md), and [Claim-evidence matrix](docs/evidence/claim-evidence-matrix.md).

## 4. Quick facts

| Property | Authoritative value | Source |
|---|---|---|
| Platform version | `0.4.0` | [`pyproject.toml`](pyproject.toml) |
| Scientific interface architecture | `ENTER-SIS 4.0` (backward-compatible with ENTER-SIS 3.0 contracts) | [`compatibility.toml`](compatibility.toml) |
| Documentation programme | `ENTER-DOCS 2.0` (validation-aware scientific documentation) | [`docs/documentation-policy.md`](docs/documentation-policy.md) |
| Workspace packages | `11` (`7` core + `2` experimental `ADR-005` + `2` ENTER-SIS 4.0 multimodal) | [`docs/catalog/packages.json`](docs/catalog/packages.json) |
| CLI commands | `24` top-level commands (`enter-genomics <cmd>`) | [`docs/catalog/cli.json`](docs/catalog/cli.json) |
| Governance ledgers | `7` (`L1` Data through `L7` Claims) | [`docs/governance/seven-ledgers.md`](docs/governance/seven-ledgers.md) |
| Platform gates | `16` (`A`–`P`, distinct from `VAL-01`–`VAL-16`) | [`docs/governance/release-gates.md`](docs/governance/release-gates.md) |
| Standing invariants | `12` (`INV-001`–`INV-012`, including `BAR_INCREMENT = 0`, `MISS != 0.0`) | [`docs/governance/scientific-invariants.md`](docs/governance/scientific-invariants.md) |
| Interpretation boundaries | `8` (`DISC-001`–`DISC-008`) | [`docs/governance/interpretation-boundaries.md`](docs/governance/interpretation-boundaries.md) |
| Python support | `>= 3.11` (`3.11`, `3.12`, `3.13`) | [`pyproject.toml`](pyproject.toml) |

## 5. Scientific engines

All 11 workspace packages retain their standalone Python namespaces under `packages/` and are mapped explicitly to ENTER-VALIDATE study coverage (blanket engine-level pass claims are prohibited):

| Engine ID | Package | Version | Namespace | Role | Lifecycle | Validation card |
|---|---|---|---|---|---|---|
| `ENG-CORE` | `enter-core` | `2.1.0` | `enter_core` | Shared kernels, typed missingness, contracts | Core | [Engine](docs/engines/enter-core.md) · [Validation](docs/validation/engines/enter-core.md) |
| `ENG-LDSC` | `enter-ldsc` | `3.0.0` | `enter_ldsc` | Heritability, genetic correlation, enrichment | Core | [Engine](docs/engines/enter-ldsc.md) · [Validation](docs/validation/engines/enter-ldsc.md) |
| `ENG-MAGMA` | `enter-magma` | `3.0.0` | `enter_magma` | Variant-to-gene, gene & gene-set association | Core | [Engine](docs/engines/enter-magma.md) · [Validation](docs/validation/engines/enter-magma.md) |
| `ENG-TWAS` | `enter-twas` | `3.1.0` | `enter_twas` | Molecular prediction, TWAS, SMR/HEIDI | Core | [Engine](docs/engines/enter-twas.md) · [Validation](docs/validation/engines/enter-twas.md) |
| `ENG-COLOC` | `enter-coloc` | `3.1.0` | `enter_coloc` | Shared-signal colocalization & sensitivity | Core | [Engine](docs/engines/enter-coloc.md) · [Validation](docs/validation/engines/enter-coloc.md) |
| `ENG-MR` | `enter-mr` | `1.0.0` | `enter_mr` | Mendelian randomization & identification | Core | [Engine](docs/engines/enter-mr.md) · [Validation](docs/validation/engines/enter-mr.md) |
| `ENG-CGR` | `cgr-enter` | `8.1.0` | `cgr_enter` | Multi-omic context & perturbation auditing | Core | [Engine](docs/engines/cgr-enter.md) · [Validation](docs/validation/engines/cgr-enter.md) |
| `ENG-FMAP` | `enter-fmap` | `0.1.0` | `enter_fmap` | Fine-mapping equivalence & partial ID | Experimental (`ADR-005`) | [Engine](docs/engines/enter-fmap.md) · [Validation](docs/validation/engines/enter-fmap.md) |
| `ENG-PRS` | `enter-prs` | `0.1.0` | `enter_prs` | Polygenic score transfer contracts | Experimental (`ADR-005`) | [Engine](docs/engines/enter-prs.md) · [Validation](docs/validation/engines/enter-prs.md) |
| `ENG-CELL` | `enter-cell` | `0.1.0` | `enter_cell` | Donor-aware single-cell pseudobulk | ENTER-SIS 4.0 (`NO_REGISTERED_EV_STUDY`) | [Engine](docs/engines/enter-cell.md) · [Validation](docs/validation/engines/enter-cell.md) |
| `ENG-SPATIAL` | `enter-spatial` | `0.1.0` | `enter_spatial` | Spatial coverage & restricted nulls | ENTER-SIS 4.0 (`NO_REGISTERED_EV_STUDY`) | [Engine](docs/engines/enter-spatial.md) · [Validation](docs/validation/engines/enter-spatial.md) |

See [Capability-to-evidence matrix](docs/evidence/capability-evidence-matrix.md) and [Implementation status](docs/implementation-status.md).

## 6. Installation

Install the root platform and all **11 workspace packages** in editable mode (Python `>= 3.11`):

```bash
pip install --no-build-isolation -e packages/enter-core   -e packages/enter-ldsc   -e packages/enter-magma   -e packages/enter-twas   -e packages/enter-coloc   -e packages/enter-mr   -e packages/cgr-enter   -e packages/enter-fmap   -e packages/enter-prs   -e packages/enter-cell   -e packages/enter-spatial   -e .
```

See [Installation guide](docs/getting-started/installation.md) and [Environment and compatibility](docs/getting-started/environment.md).

## 7. Quick start

```bash
# Check workspace health, installed versions, and registry integrity
enter-genomics doctor

# Inspect capabilities and verified public registries
enter-genomics capabilities
enter-genomics registry list

# Run the offline SYNTHETIC DEMONSTRATION (software orchestration only — NOT empirical evidence)
enter-genomics validate studies/synthetic_end_to_end/study.json
enter-genomics run studies/synthetic_end_to_end/study.json --out /tmp/enter_demo
enter-genomics verify-ledger /tmp/enter_demo
enter-genomics verify-gates /tmp/enter_demo
```

> **Synthetic demonstration notice (`synthetic_validation`):** `studies/synthetic_end_to_end/study.json` verifies software orchestration and ledger integrity only. It is **not** empirical genomic evidence, independent replication, or statistical identification.

## 8. Scientific workflows

ENTER-Genomics exposes **24 CLI commands** (authoritative inventory in [`docs/catalog/cli.json`](docs/catalog/cli.json) and [`docs/reference/cli.md`](docs/reference/cli.md)):

- **Execution & verification:** `version`, `doctor`, `capabilities`, `registry`, `validate`, `plan`, `run`, `verify-ledger`, `verify-gates`, `lint-ast`, `lint-claims`, `report`, `replay`, `data`, `workspace`.
- **Benchmarks & formal checks:** `benchmark`, `formal`.
- **Quarantined research initiatives (`ADR-005`):** `research`, `atlas`, `shield`, `resolve`, `evidence`, `discriminate`, `algorithms`.

See [Execution lifecycle](docs/architecture/execution-lifecycle.md), [Python API reference](docs/reference/python-api.md), and [Benchmark taxonomy](docs/benchmarks/benchmark-taxonomy.md).

## 9. Architecture

```text
ENTER-Genomics (0.4.0 / ENTER-SIS 4.0)
├── src/enter_genomics/          Contracts, 7 Ledgers, Platform Gates A–P, CLI, Companion
├── packages/ (11 packages)      7 Core Engines + 2 Experimental (ADR-005) + 2 Multimodal 4.0
├── registries/                  Authoritative JSON/TOML registries & snapshots.lock.json
├── validation.lock.toml         Pinned ENTER-VALIDATE 2.0.0 dependency (4d9f5b2ef2)
├── docs/                        ENTER-DOCS 2.0 (Software, Science, Validation, Evidence, LLM)
└── tools/                       Catalog builders, drift checks, validation-doc verifiers
```

See [Architecture overview](docs/architecture/overview.md), [ENTER-SIS 4.0](docs/architecture/enter-sis-4.md), [Validation integration](docs/architecture/validation-integration.md), and [Repository map](docs/architecture/repository-map.md).

## 10. ENTER-VALIDATE integration

ENTER-Genomics and ENTER-VALIDATE maintain strict architectural separation to prevent circular validation:

- **ENTER-Genomics** owns production scientific engines, ENTER-SIS 4.0 contracts, seven-ledger governance, and derived documentation snapshots.
- **ENTER-VALIDATE** owns preregistered study designs (`EV-101`–`EV-404`), open-access dataset eligibility (`D01`–`D10`), independent reference comparators, validation gates (`VAL-01`–`VAL-16`), and authoritative empirical evaluation reports.
- **Synchronization:** `validation.lock.toml` and `registries/external_validation/snapshots.lock.json` pin the validation revision; `tools/validation_docs/` and `tools/documentation/check_validation_docs_v2.py` verify schema integrity, crosswalks, freshness, and claim boundaries in CI.

See [Validation portal](docs/validation/index.md), [Validation integration architecture](docs/architecture/validation-integration.md), and [Unresolved obligations](docs/validation/unresolved-obligations.md).

## 11. Scientific governance

Seven structured ledgers (`L1` Data, `L2` Execution, `L3` Statistical, `L4` Identification, `L5` Independence, `L6` Validation, `L7` Claims) and 16 Platform Gates (`A`–`P`) enforce standing invariants `INV-001`–`INV-012` and interpretation boundaries `DISC-001`–`DISC-008`. Platform Gates `A`–`P` govern internal platform integrity and are explicitly distinct from ENTER-VALIDATE's `VAL-01`–`VAL-16`.

See [Seven ledgers](docs/governance/seven-ledgers.md), [Ledger-to-validation crosswalk](docs/validation/crosswalks/ledgers-to-validation.md), and [Platform gates to validation crosswalk](docs/validation/crosswalks/platform-gates-to-validation.md).

## 12. Evidence and interpretation

ENTER-DOCS 2.0 separates software implementation, test execution, reference comparison (`V1`), empirical evaluation (`V2`), statistical identification (`V3`), external reproducibility (`V4`), and governance evaluation (`V5`). Missing evidence remains explicitly typed (`MISS != 0.0`), blocked states (`BLOCKED_DATA`, `BLOCKED_CAPABILITY`) are never coerced to `PASSED`, and failed or inconclusive findings are preserved permanently in the [Negative results register](docs/evidence/negative-results.md).

See [Identification and estimands](docs/science/identification.md), [Evidence independence](docs/governance/evidence-independence.md), and [Interpretation boundaries](docs/governance/interpretation-boundaries.md).

## 13. Reproducibility

Every run emits deterministic manifests, SHA-256 checksums, execution witnesses, and offline Scientific Companion reports. Across repositories, validation provenance binds target commit, validator commit, protocol digest, dataset digests, comparator versions, and evaluation artifacts. Verified checksums establish artifact integrity, not empirical validity or independent replication.

See [Reproducibility overview](docs/reproducibility/overview.md) and [Cross-repository validation provenance](docs/reproducibility/validation-provenance.md).

## 14. Research and experimental capabilities

Research initiatives—`ENTER-RESOLVE`, `ENTER-ATLAS`, `ENTER-SHIELD` (`SHIELD-R1`–`SHIELD-R8`), `ENTER-DISCRIMINATE`, `ENTER-EVIDENCE`, `ENTER-VERIFY`, `ENTER-LINEAGE`, `enter-fmap`, `enter-prs`, and the 14 Revision 1 algorithmic modules—are quarantined under **ADR-005**. Experimental outputs cannot trigger automatic scientific promotion (`BAR_INCREMENT = 0`).

See [Research validation readiness](docs/research/validation-readiness.md) and [Experimental quarantine policy](docs/governance/experimental-quarantine.md).

## 15. Documentation navigation

- **Start here:** [`docs/index.md`](docs/index.md) · [`docs/scientific-status.md`](docs/scientific-status.md) · [`docs/implementation-status.md`](docs/implementation-status.md) · [`docs/known-limitations.md`](docs/known-limitations.md)
- **Validation & evidence:** [`docs/validation/index.md`](docs/validation/index.md) · [`docs/evidence/index.md`](docs/evidence/index.md) · [`docs/evidence/capability-evidence-matrix.md`](docs/evidence/capability-evidence-matrix.md) · [`docs/validation/unresolved-obligations.md`](docs/validation/unresolved-obligations.md)
- **Releases & audit:** [`CHANGELOG.md`](CHANGELOG.md) · [`docs/releases/0.4.0/validation-status.md`](docs/releases/0.4.0/validation-status.md) · [`docs/development/documentation-audit.md`](docs/development/documentation-audit.md)
- **LLM & machine-readable:** [`AGENTS.md`](AGENTS.md) · [`llms.txt`](llms.txt) · [`docs/llm/context-packs.md`](docs/llm/context-packs.md) · [`docs/catalog/validation.json`](docs/catalog/validation.json) · [`docs/catalog/capability-evidence.json`](docs/catalog/capability-evidence.json)

## 16. Contribution, citation and license

See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CITATION.cff`](CITATION.cff), [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md), and [`LICENSE`](LICENSE) (MIT).

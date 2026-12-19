---
document_id: DOC-AUDIT-002
title: ENTER-DOCS 2.0 Documentation and Evidence Reconciliation Audit
document_type: audit-report
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - audit
  - enter-docs-2
  - reconciliation
  - enter-validate
related_documents:
  - README.md
  - docs/validation/revision-compatibility.md
  - docs/validation/unresolved-obligations.md
---
# ENTER-DOCS 2.0 Documentation and Evidence Reconciliation Audit

This Phase 0 audit reconciles every documented inconsistency identified during the ENTER-DOCS 2.0 upgrade of `cheungngo/enter-genomics` (`0.4.0`) against authoritative repository metadata (`pyproject.toml`, `compatibility.toml`, `src/enter_genomics/cli/main.py`, `registries/external_validation/snapshots.lock.json`, and `crosswalks.toml`).

## Reconciled inconsistencies

| # | Previously observed discrepancy | Authoritative finding | Resolution applied |
|---|---|---|---|
| 1 | Workspace package count (`9` vs `11`) | `packages/`, `compatibility.toml`, and `docs/catalog/packages.json` contain **11** packages: 7 core + 2 experimental (`enter-fmap`, `enter-prs`) + 2 ENTER-SIS 4.0 multimodal (`enter-cell`, `enter-spatial`). | Reconciled across `README.md`, `AGENTS.md`, `llms.txt`, `docs/engines/`, and editable install commands. `enter-cell` and `enter-spatial` explicitly carry `NO_REGISTERED_EV_STUDY`. |
| 2 | Platform version in README diagram (`0.2.0` vs `0.4.0`) | `pyproject.toml` and `compatibility.toml` declare version `0.4.0`. | Updated README architecture diagram to `0.4.0 / ENTER-SIS 4.0`. |
| 3 | Architecture naming (`ENTER-SIS 3.0`, `3.1`, `4.0`) | `compatibility.toml` sets `scientific_interface_target = "ENTER-SIS-4.0"` while maintaining backward compatibility with ENTER-SIS 3.0 contracts. | Standardized root and LLM documentation to `ENTER-SIS 4.0 (backward-compatible with ENTER-SIS 3.0 contracts)`. |
| 4 | Governance challenge count (`18` vs `36`) | `docs/validation/governance-evidence.md` confirms historical `0.1.0` pilot covered `GOV-001`–`GOV-018` (18), whereas ENTER-VALIDATE `2.0.0` indexes `GOV-001`–`GOV-036` (36), all awaiting version-bound execution. | Documented both populations explicitly with revision scope; zero unsupported pass totals published. |
| 5 | Validation revision status | `snapshots.lock.json` pins `enter-validate 2.0.0 @ 4d9f5b2ef2ce5531098372b3760517e6eb701e34` with `target.commit = null` and `snapshot_status = TARGET_REVISION_UNVERIFIED`. | Codified in `validation.lock.toml`, README dashboard, and `docs/validation/revision-compatibility.md`. |
| 6 | CLI command inventory (`23` vs `24`) | `docs/catalog/cli.json` (generated from `build_parser()`) contains **24** top-level commands. | Updated README and catalogs to 24 commands; enforced by `check_documentation_drift.py`. |
| 7 | Package README validation disclosures | 9 of 11 `packages/*/README.md` lacked ENTER-VALIDATE and interpretation-boundary sections. | Added standardized scientific validation and interpretation boundary sections to all 11 package READMEs. |
| 8 | Missing engine documentation & evidence cards | `docs/engines/` lacked `enter-fmap.md` and `enter-prs.md`; `docs/validation/engines/` lacked `enter-cell.md` and `enter-spatial.md`. | Created all missing engine docs and added standardized Scientific Evidence Cards to all 11 engines. |
| 9 | Gate namespace separation (`A`–`P` vs `VAL-01`–`VAL-16`) | Platform Gates `A`–`P` belong to ENTER-Genomics; `VAL-01`–`VAL-16` belong to ENTER-VALIDATE; `DOC-VAL-001`–`DOC-VAL-020` belong to ENTER-DOCS 2.0 CI. | Preserved three distinct namespaces with explicit crosswalks and no 1:1 equation. |

## Standing invariants preserved

- `BAR_INCREMENT = 0` (`INV-001`).
- `MISS != 0.0` (`INV-002`).
- ADR-005 experimental quarantine preserved for `enter-fmap`, `enter-prs`, and all research initiatives.
- No unobserved empirical results, passed gates, or verified commits were fabricated.

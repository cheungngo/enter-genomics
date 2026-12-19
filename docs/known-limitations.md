---
document_id: DOC-LIMIT-001
title: Known Limitations
document_type: reference
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - limitations
  - caveats
  - scope
related_documents:
  - docs/catalog/limitations.json
  - docs/implementation-status.md
---
# Known Limitations

Machine-readable equivalent: `docs/catalog/limitations.json`.

- **LIM-001 — Synthetic demonstration is not empirical validation:** Passing `studies/synthetic_end_to_end/study.json` proves workflow orchestration, ledger checksums, and reporting integrity only.
- **LIM-002 — Platform Gates A–P require external empirical artifacts for full sign-off:** Gates without supplied empirical artifacts report `NOT_RUN` or `INCONCLUSIVE`.
- **LIM-003 — Upstream git commit history requires separate import:** Run `bash tools/migration/import_git_histories.sh` against the upstream GitHub URLs to attach full non-squashed commit ancestry.
- **LIM-004 — YAML manifests require PyYAML:** JSON manifests use Python standard-library `json`; `.yaml`/`.yml` manifests require installing `pyyaml` (`pip install -e ".[dev]"`).
- **LIM-005 — Lazy facades require installed domain packages:** Accessing `enter_genomics.ldsc` (or other facades) without installing the engine raises `CapabilityUnavailableError`.
- **LIM-006 — Legacy engines target ENTER-SIS 2.0/2.1:** Platform orchestration bridges engines to ENTER-SIS 3.0 until coordinated minor releases listed in `compatibility.toml` complete.

## External scientific validation gaps (`ENTER-VALIDATE`)

- Version-bound empirical validation against `enter-genomics 0.4.0` is not yet complete (`TARGET_REVISION_UNVERIFIED`); see [Validation Limitations](validation/validation-limitations.md), [Negative Findings](validation/reports/negative-findings.md), and [Unresolved Obligations](validation/reports/unresolved-obligations.md).
- `enter-cell` and `enter-spatial` (`0.1.0`) do not yet have registered study coverage in `enter-validate/registries/validation/engine_coverage.toml` (`NF-004`).

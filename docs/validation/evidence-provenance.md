---
document_id: DOC-VAL-020
title: "Evidence Provenance and Snapshot Lifecycle"
document_type: validation-specification
component: ENTER-Genomics
scope: external-validation
status: active
documentation_version: "1.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - validation
  - enter-validate
  - scientific-governance
related_documents:
  - docs/validation/index.md
  - docs/validation/validation-status.md
---
# Evidence Provenance and Snapshot Lifecycle

Every version-bound scientific validation publication in ENTER-Genomics must be backed by an immutable snapshot lock (`registries/external_validation/snapshots.lock.json`) verified against `schemas/external_validation/snapshot.schema.json`.

## Mandatory provenance fields

- Independently captured, distinct 40-character Git SHAs for both `target.commit` and `validator.commit`.
- SHA-256 digests for `protocols.toml`, `thresholds.toml`, `preregistration.lock.json`, and the evidence report.
- Explicit `review` status, `comparator_identities`, `dataset_digests`, and `bar_increment = 0`.
- Upstream digest invalidation propagates automatically (`VD-008`), and target version or commit changes mark affected evidence `STALE` (`VALDOC-INV-009`).


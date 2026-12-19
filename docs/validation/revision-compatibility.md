---
document_id: DOC-VAL-031
title: Validation Revision Compatibility Rules
document_type: validation-policy
component: ENTER-Genomics
scope: external-validation
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - revision-compatibility
  - validation
  - provenance
  - snapshot
related_documents:
  - validation.lock.toml
  - docs/validation/validation-status.md
  - docs/releases/0.4.0/evidence-compatibility.md
---
# Validation Revision Compatibility Rules

Validation evidence is strictly **revision-scoped**. Validation of one software revision never automatically validates subsequent revisions.

## Current compatibility state (`0.4.0`)

- **Target repository:** `cheungngo/enter-genomics` (`0.4.0`, `target.commit = null`)
- **Pinned validator:** `cheungngo/enter-validate` (`2.0.0 @ 4d9f5b2ef2ce5531098372b3760517e6eb701e34`)
- **Compatibility status:** `TARGET_REVISION_UNVERIFIED`

## Change-impact evidence treatment

| Code or documentation modification | Required evidence treatment |
|---|---|
| Typographical documentation fix or formatting | Existing evidence may remain applicable |
| Documentation reorganization | Existing evidence may remain applicable |
| CLI presentation or formatting change | Review interface-specific and witness evidence |
| Numerical kernel or solver change | Re-evaluate affected `V1` reference parity & numerical checks |
| Statistical model, prior, or threshold change | Re-evaluate affected `V2` empirical and `V3` identification evidence |
| Dataset parsing or harmonisation change | Re-evaluate affected `D01`–`D10` and `L1`/`L5` evidence |
| Governance policy, ledger, or gate change | Re-evaluate affected `EV-404` (`GOV-001`–`GOV-036`) challenges |
| Scientific claim wording or policy change | Re-evaluate claim-specific evidence mappings |

---
document_id: DOC-POLICY-001
title: Documentation Policy
document_type: policy
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - policy
  - normative
  - drift
  - automation
---
# Documentation Policy

## Normative vocabulary

| Keyword | Meaning |
|---|---|
| `MUST` | Mandatory requirement enforced by code, tests, or governance policy |
| `MUST NOT` | Prohibited behavior |
| `SHOULD` | Recommended practice |
| `MAY` | Optional behavior |
| `IMPLEMENTED` | Verified to exist in source code |
| `TESTED` | Verified by executed test runs |
| `VERIFIED` | Specified verification checks passed (never implies universal scientific proof) |
| `UNKNOWN` | Insufficient evidence available |
| `PLANNED` | Intended future capability not yet implemented |

## Generated vs. authored artifacts

- **Generated deterministically (`tools/documentation/`):** `docs/catalog/*.json`, `docs/catalog/retrieval-index.jsonl`, `docs/reference/cli.md`, `docs/reference/python-api.md`, `llms.txt`, `llms-full.txt`.
- **Expert-authored:** scientific interpretation boundaries, governance rationale, architecture narrative, and known limitations.
- Automation MUST NOT turn the presence of a Python symbol into a claim of scientific validation.

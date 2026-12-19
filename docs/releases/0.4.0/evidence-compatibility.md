---
document_id: DOC-REL-040-002
title: "Release 0.4.0 — Evidence Compatibility Statement"
document_type: release-compatibility
component: ENTER-Genomics
scope: release
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - release-0.4.0
  - evidence-compatibility
  - revision-policy
related_documents:
  - docs/validation/revision-compatibility.md
  - docs/releases/0.4.0/validation-status.md
---
# Release 0.4.0 — Evidence Compatibility Statement

Because `0.4.0` introduced ENTER-SIS 4.0 integrity contracts, P0 numerical repairs, Revision 1 experimental modules, and two new multimodal packages (`enter-cell`, `enter-spatial`), prior pre-`0.4.0` pilot artifacts are **not** silently carried forward.

| Release change category | Compatibility status | Required action |
|---|---|---|
| Documentation-only ENTER-DOCS 2.0 upgrade | Compatible with `0.4.0` contracts | Enforced by `validate_documentation.py` & `check_validation_docs_v2.py` |
| Numerical & contract upgrades in `0.4.0` | `TARGET_REVISION_UNVERIFIED` | Execute `EV-101`–`EV-404` against pinned `0.4.0` Git commit |
| Governance updates (`A`–`P`, 7 ledgers) | `TARGET_REVISION_UNVERIFIED` | Execute full `GOV-001`–`GOV-036` suite (`G1`–`G4`) |
| New `enter-cell` and `enter-spatial` packages | `NO_REGISTERED_EV_STUDY` | Register studies in `ENTER-VALIDATE` before making empirical claims |

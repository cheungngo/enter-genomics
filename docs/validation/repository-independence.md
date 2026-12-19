---
document_id: DOC-VAL-006
title: "Repository and Scientific Independence"
document_type: validation-guide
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
# Repository and Scientific Independence

ENTER-VALIDATE is a separately maintained validation codebase designed to support independent reference comparison, falsification, and external reproduction. Because both `cheungngo/enter-genomics` and `cheungngo/enter-validate` are currently maintained under the same GitHub owner, separate repositories alone are **not** described as an independent third-party scientific audit.

## Four distinct independence dimensions

| Independence dimension | Meaning | Current status |
|---|---|---|
| Repository independence | Separate source trees, release histories, and zero circular runtime dependency | Established |
| Implementation independence | Comparator not derived from target implementation | Registered (`C0`–`C5` tracked per comparator) |
| Dataset independence | No disqualifying sample or cohort overlap (`VERIFIED_INDEPENDENT`) | Audited per study (`VAL-09`) |
| Investigator independence | Reproduction or review conducted by independent external researchers | `NOT_STARTED` (`VAL-16`) |


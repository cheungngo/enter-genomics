---
document_id: DOC-RES-VAL-001
title: Research Initiatives and Experimental Validation Readiness
document_type: research-governance
component: ENTER-Genomics
scope: experimental
status: active
documentation_version: "2.0"
source_revision: "4d9f5b2ef2ce5531098372b3760517e6eb701e34"
keywords:
  - research
  - experimental
  - ADR-005
  - validation-readiness
related_documents:
  - docs/governance/experimental-quarantine.md
  - docs/validation/crosswalks/research-to-validation.md
---
# Research Initiatives and Experimental Validation Readiness

> **Experimental research — ADR-005**
>
> All capabilities in `ENTER-RESOLVE`, `ENTER-ATLAS`, `ENTER-SHIELD`, `ENTER-DISCRIMINATE`, `ENTER-EVIDENCE`, `ENTER-VERIFY`, `ENTER-LINEAGE`, `enter-fmap`, `enter-prs`, and Revision 1 algorithmic modules are provided for research and evaluation only. They are **not** eligible for automatic scientific promotion. An implemented algorithm, mathematical derivation, abstract verification, or passing software test does not independently establish empirical genomic validity. `BAR_INCREMENT = 0`.

## Research maturity stages (non-transitive)

| Stage | Meaning | Does not automatically establish |
|---|---|---|
| 1. Research proposal | Scientific idea documented | Operational code |
| 2. Mathematical formulation | Formal definitions and theorem statements recorded | Empirical accuracy |
| 3. Proof obligation | Required formal or numerical obligations listed | Verified proof |
| 4. Prototype | Experimental implementation under ADR-005 | Production eligibility |
| 5. Software verification | Unit/metamorphic tests executed | Empirical reliability |
| 6. Reference comparison | Independent comparator check (`V1`) | Statistical identification |
| 7. Empirical validation | Preregistered public-data evaluation (`V2`–`V3`) | Automatic promotion |
| 8. Governance evaluation | `EV-404` overclaim resistance tested (`V5`) | Clinical validity |
| 9. Promotion review | Explicit, separately governed ADR review | Always disabled by default (`BAR_INCREMENT = 0`) |

See [`docs/validation/crosswalks/research-to-validation.md`](../validation/crosswalks/research-to-validation.md) for the mapping of experimental initiatives to registered ENTER-VALIDATE studies.

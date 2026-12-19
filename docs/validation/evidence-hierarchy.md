---
document_id: DOC-VAL-007
title: "Evidence Hierarchy (E0–E5)"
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
# Evidence Hierarchy (`E0`–`E5`)

Imported verbatim from `cheungngo/enter-validate@4d9f5b2ef2` (`docs/research/validate/evidence_hierarchy.md`):

| Level | Evidence type | Permitted interpretation |
|---|---|---|
| `E0` | Contract and schema verification | Software compliance |
| `E1` | Mathematical and numerical verification using empirical matrices | Computational correctness |
| `E2` | Reproduction of published empirical analyses | Reference consistency |
| `E3` | Independent cohort evaluation | Empirical reproducibility |
| `E4` | Orthogonal experimental evidence | Biological corroboration |
| `E5` | Prospective or clinically validated evidence | Outside this programme |

No study automatically promotes `E0`–`E4` evidence into causal (`INV-007`) or clinical (`INV-008`) claims, nor promotes experimental packages out of `ADR-005` quarantine (`BAR_INCREMENT = 0`).

`E0`–`E5` (scientific evidence hierarchy), `C0`–`C5` ([Comparator Maturity](comparator-maturity.md)), and `G0`–`G4` ([Governance Evidence Classes](governance-evidence.md)) are three independent classification systems and are never collapsed.


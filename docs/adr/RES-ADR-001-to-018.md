---
document_id: DOC-ADR-RESOLVE
title: ENTER-RESOLVE Architecture Decision Records (RES-ADR-001 to RES-ADR-018)
document_type: adr
component: enter-genomics
status: active
---

# ENTER-RESOLVE Architecture Decision Records

- **RES-ADR-001**: ENTER-RESOLVE is a cross-package initiative (no unnecessary standalone repos).
- **RES-ADR-002**: Research programs (`registries/research/programs.toml`) remain strictly separate from executable methods (`registries/methods.json`).
- **RES-ADR-003**: `ENTER-FMAP` (`FMAP-R5`) owns partial-identification and refinement comparison representations.
- **RES-ADR-004**: `ENTER-Core` (`enter_core.observation`) owns domain-independent observation and design-geometry contracts.
- **RES-ADR-005**: Preserve existing ADR-005 experimental quarantine and `BAR_INCREMENT = 0`.
- **RES-ADR-006..009**: Resolution is target-specific; exact vs approximate equivalence remain distinct; original membership and selection history are preserved.
- **RES-ADR-010..011**: Association configurations are not causal graphs; missing molecular layers remain unavailable rather than zero.
- **RES-ADR-012..013**: Meta-regression (`Margin-MEGA`) is separate from Mendelian randomization (`ENTER-MR`); no unconditional ancestry-based transfer hierarchy.
- **RES-ADR-014..018**: Mathematical manuscript transfers require independent target-domain proof; calibration is claim-specific; Scientific Companion reports competing explanations; formal statements remain `PROPOSED` until kernel-checked; standalone package compatibility is preserved.

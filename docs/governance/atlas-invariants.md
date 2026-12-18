---
document_id: DOC-GOV-ATLAS-001
title: ENTER-ATLAS Scientific Invariants
status: active
---

# ENTER-ATLAS Scientific Invariants (`ATLAS-INV-001` .. `ATLAS-INV-030`)

ENTER-ATLAS preserves standing platform invariants `INV-001..INV-012` and `RES-INV-001..RES-INV-024` without renumbering and adds `ATLAS-INV-001` through `ATLAS-INV-030` (authoritative source: `registries/research/atlas/invariants.toml`).

Key enforced principles (active under `python -O`):

- `ATLAS-INV-001` / `ATLAS-INV-002`: Missing measurements are not observed zeros, and observed zeros are not automatically missing.
- `ATLAS-INV-006` / `ATLAS-INV-007` / `ATLAS-INV-026`: Cell, spot, section, and method counts do not inflate biological donor counts or independent genetic replication.
- `ATLAS-INV-016`: Combined regional significance is distinct from regional mean-effect uncertainty.
- `ATLAS-INV-017`: Observed cellular variability does not automatically identify intrinsic biological heterogeneity.
- `ATLAS-INV-020` / `ATLAS-INV-025`: Continuous annotation support remains distinct from weighted mass; ordinary S-LDSC remains distinct from covariate-adjusted LDSC.
- `ATLAS-INV-029` / `ATLAS-INV-030`: All experimental results remain non-promotable (`BAR_INCREMENT = 0`) and cannot be promoted to causal or clinical claims.

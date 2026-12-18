---
document_id: DOC-RES-EVIDENCE-001
title: ENTER-EVIDENCE, ENTER-VERIFY, and ENTER-LINEAGE Initiative
status: experimental
---

# ENTER-EVIDENCE, ENTER-VERIFY, and ENTER-LINEAGE

ENTER-EVIDENCE is a coordinated platform-integrity and verification initiative under **ENTER-SIS 3.0** (`BAR_INCREMENT = 0`, ADR-005 quarantined, non-promotable, `executable_estimator = false`) spanning 12 programs (`EV-R1` through `EV-R12`), 30 invariants (`EV-INV-001..030`), 10 canonical append-only errata (`ERR-001` through `ERR-010`), and automated manuscript-lineage auditing.

## Platform Correctness & Governance Upgrades (P0)

- **Canonical Package Membership (`src/enter_genomics/governance/membership.py`)**: Separates `MIGRATION_PACKAGES` (the 7 originally migrated repositories), `WORKSPACE_PACKAGES` (all declared workspace packages in `compatibility.toml`), and `LEGACY_NAMESPACES`. Gates A, B, and C check exact set-membership equality via `ComponentGateInventory` instead of integer counts.
- **Profile-Aware Gate P (`src/enter_genomics/governance/gates.py`)**: Requires `status == PASSED`, `executed == True`, and `evidence_verified == True` for every profile-required upstream gate; unwitnessed `NOT_APPLICABLE` downgrades Gate P to `INVALID_EVIDENCE`.
- **Typed Computational Abstention (`src/enter_genomics/workflow/abstention.py`)**: `ENTER-ABSTAIN` (`EG-704`) records timeouts, memory limits, and non-convergence as `AbstentionRecord` inside `ComputationAttempt`, strictly forbidding `0.0` substitution or null-evidence interpretation.
- **Workflow Provenance (`src/enter_genomics/workflow/engine.py`)**: Tracks task-specific `input_artifact_ids`, derives `EvidenceAxes` from observed results rather than engine presence alone, and assigns per-result claim ceilings in Ledger L6.
- **Immediate Mathematical & Contract Fixes**:
  1. Scale-invariant linear target estimability ($\rho_c = \|P_{\ker A} c\|_2 / \|c\|_2$, $\kappa_c + \rho_c^2 = 1$, `ZERO_TARGET`, `NUMERICAL_RANK_UNRESOLVED`) in `packages/enter-core/src/enter_core/observation/geometry.py`.
  2. Matrix inertia $(n_+, n_-, n_0)$ separated from full numerical rank ($n_+ + n_-$) in `packages/enter-fmap/src/enter_fmap/diagnostics/numerical.py`.
  3. Structured `ObservationRefinementWitness` replacing symbolic fallback strings in `packages/enter-fmap/src/enter_fmap/resolution/refinement.py`.
  4. Explicit `DependenceStatus` (`UNKNOWN_DEPENDENCE` vs `VERIFIED_INDEPENDENT`) in `src/enter_genomics/evidence/graph.py`.
  5. Parent `MatrixCertificate` verification, dimension checks, strict bijection permutation validation, and explicit `subset_ld_and_effects` in `src/enter_genomics/contracts/variants.py`.

## Registered Programs (`EV-R1`–`EV-R12`) & Lineage Guards

- `EV-R1` (`ENTER-WITNESS` / `EG-702`): `CounterexampleWitness` enforcing `DOES_NOT_IMPLY != IMPLIES_NOT`.
- `EV-R2` (`ENTER-COVERAGE` / `EG-716`) & `EV-R3` (`ENTER-RECOVERY` / `EG-711`): Target coverage $\kappa_c$ and target-vs-full recovery separation.
- `EV-R4` (`ENTER-CONSENSUS` / `EG-713`): L4 `CompetingExplanationSet` without forced single winners.
- `EV-R5` (`ENTER-SUPPLY-CERT` / `EG-707`): `AnnotationProvenance` separating externally supplied vs outcome-fitted annotations.
- `EV-R6`–`EV-R11`: `ENTER-SYNERGY`, `ENTER-REDUNDANCY`, `ENTER-PERSIST`, `ENTER-INFLUENCE`, `ENTER-LOSS`, and `ENTER-BOUNDARY`.
- `EV-R12` (`ENTER-ROBUST-CLAIM` / `EG-710`): Structural single-scalar insufficiency check in `src/enter_genomics/governance/errata.py`.
- **Lineage & Withdrawal Enforcement (`tools/research/manuscript_identity.py`)**: Permanently enforces `EG-ALG-05` as `WITHDRAWN`, keeps `Host-C-*` / Companion Host A/B records strictly `DOCUMENTARY_ONLY`, and audits the 9 reconciled appendix ID mismatches.

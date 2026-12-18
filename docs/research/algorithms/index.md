---
document_id: DOC-RES-ALGO-001
title: New Algorithmic Results (Revision 1 — EG-ALG-09B through EG-ALG-21)
document_type: research
component: ENTER-Genomics
scope: repository
status: active
documentation_version: "1.0"
source_revision: null
keywords:
  - algorithms
  - adr-005
  - consensus
  - resolution
  - dependence-lp
  - metric-coverage
related_documents:
  - docs/implementation-status.md
  - docs/architecture/integrity-and-resolution.md
---
# New Algorithmic Results (Revision 1: `EG-ALG-09B`–`EG-ALG-21`)

All 14 computational extensions from *ENTER-Genomics — New Algorithmic Results, Revision 1* are implemented under `src/enter_genomics/algorithms/` and quarantined under **ADR-005** (`experimental = True`, `adr_005_quarantined = True`, `BAR_INCREMENT = 0`).

> **Governance boundary:** These implementations pass deterministic unit tests reproducing every worked synthetic example from Revision 1. Independent mathematical proof review and empirical genomic validation have **not** yet been performed; production promotion remains refused (`BAR_INCREMENT = 0`).

## Algorithm catalog

| ID | Proposed Name | Module | Principal Result | Status |
|---|---|---|---|---|
| `EG-ALG-09B` | `ENTER-RCONSENSUS` | `consensus_and_capacity.py` | Minimum weighted source disruption radius `r(h)` and budget-monotone retained sets `H_b` | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-10B` | `ENTER-REPCAP` | `consensus_and_capacity.py` | Certified pairwise independence capacity `[omega(G_V), omega(G_P)]` with refinement monotonicity | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-11B` | `ENTER-REFBREAK` | `resolution_and_geometry.py` | Exact affine sign-reversal radius and nonlinear quadratic remainder radius `epsilon_cert` | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-12B` | `ENTER-TRES` | `resolution_and_geometry.py` | Exact target identification interval under bounded latent norm `||x||_2 <= B` | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-12C` | `ENTER-NRES` | `resolution_and_geometry.py` | Convex noise-aware optimal linear recovery radius `R*(c)` and 5-level classification | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-13B` | `ENTER-ASSUMPTION-GAP` | `conflicts.py` | Uniform and weighted interval incompatibility radius and conflict-pair certificate | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-14B` | `ENTER-MINCONFLICT` | `conflicts.py` | Helly-bounded (`<= d + 1`) minimal convex contradiction witness extraction | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-15B` | `ENTER-MINREFINE` | `resolution_and_geometry.py` | Exact one-observation coverage gain and non-submodular joint synergy detector | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-16B` | `ENTER-CLAIM-MEET` | `consensus_and_capacity.py` | Compositional claim-ceiling set intersection `C* = cap_i C_i` and minimal denial certificates | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-17` | `ENTER-EXCLUSION-CERT` | `consensus_and_capacity.py` | Bootstrap-free arbitrary-dependence Markov exclusion error bound | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-18` | `ENTER-DEPENDENCE-LP` | `consensus_and_capacity.py` | Sharp arbitrary-dependence LP with independently verified dual certificate `(lambda_0, lambda)` | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-19` | `ENTER-JOINTSET` | `consensus_and_capacity.py` | Fréchet–Hoeffding binary joint-law ambiguity interval and threshold `SUPPORT`/`REFUSE`/`ABSTAIN` | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-20` | `ENTER-METRIC-RESOLVE` | `resolution_and_geometry.py` | Representation-invariant target coverage `kappa_{c,G}` under declared metric `G > 0` | `EXPERIMENTAL` (`TESTED`) |
| `EG-ALG-21` | `ENTER-URC` | `resolution_and_geometry.py` | Unified resolution–noise–representation certificate `R*_{G,Sigma}(c)` and conservative `Q(c) <= kappa_{c,G}` | `EXPERIMENTAL` (`TESTED`) |

## CLI inspection

```bash
enter-genomics algorithms list
```

"""Quarantined (ADR-005) consensus, independence capacity, claim-meet, and dependence-robust error algorithms.

Implements:
- EG-ALG-09B (ENTER-RCONSENSUS): Minimum evidence-source disruption radius
- EG-ALG-10B (ENTER-REPCAP): Certified lower/upper independence capacity bounds via clique numbers
- EG-ALG-16B (ENTER-CLAIM-MEET): Compositional claim-ceiling algebra & minimal denial certificates
- EG-ALG-17  (ENTER-EXCLUSION-CERT): Arbitrary-dependence Markov exclusion error bound
- EG-ALG-18  (ENTER-DEPENDENCE-LP): Sharp arbitrary-dependence LP & verifiable dual certificate
- EG-ALG-19  (ENTER-JOINTSET): Fréchet-Hoeffding binary joint-law ambiguity certificate

All outputs carry ``experimental=True``, ``adr_005_quarantined=True``, and ``bar_increment=0``.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

import numpy as np
from scipy.optimize import linprog

from enter_genomics.version import BAR_INCREMENT


# ---------------------------------------------------------------------------
# EG-ALG-09B — ENTER-RCONSENSUS
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RobustnessRadiusResult:
    explanation_id: str
    robustness_radius: float
    min_disruption_sources: tuple[str, ...]
    witness_count: int
    unique_witness_sets: int
    experimental: bool = True
    adr_005_quarantined: bool = True
    bar_increment: int = BAR_INCREMENT

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ValueError("BAR_INCREMENT must always be 0.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "algorithm_id": "EG-ALG-09B",
            "algorithm_name": "ENTER-RCONSENSUS",
            "explanation_id": self.explanation_id,
            "robustness_radius": self.robustness_radius,
            "min_disruption_sources": list(self.min_disruption_sources),
            "witness_count": self.witness_count,
            "unique_witness_sets": self.unique_witness_sets,
            "experimental": self.experimental,
            "adr_005_quarantined": self.adr_005_quarantined,
            "bar_increment": self.bar_increment,
        }


def compute_robustness_radius(
    explanation_id: str,
    witness_source_sets: Sequence[Sequence[str]],
    source_costs: Mapping[str, float] | None = None,
) -> RobustnessRadiusResult:
    """EG-ALG-09B: Minimum weighted source disruption hitting every exclusion witness."""
    raw_sets = [frozenset(str(s) for s in w) for w in witness_source_sets]
    if not raw_sets:
        return RobustnessRadiusResult(
            explanation_id=explanation_id,
            robustness_radius=0.0,
            min_disruption_sources=(),
            witness_count=0,
            unique_witness_sets=0,
        )
    if any(len(s) == 0 for s in raw_sets):
        raise ValueError("Exclusion witness with empty source set cannot be disrupted by finite source removal.")

    # Deduplicate identical witness source sets (duplicate invariance) and drop supersets
    unique_sets = sorted(set(raw_sets), key=lambda x: (len(x), sorted(x)))
    minimal_sets: list[frozenset[str]] = []
    for s in unique_sets:
        if not any(m.issubset(s) for m in minimal_sets):
            minimal_sets.append(s)

    all_sources = sorted({s for w in minimal_sets for s in w})
    costs = {s: float(source_costs[s]) if source_costs and s in source_costs else 1.0 for s in all_sources}
    for s, c in costs.items():
        if not math.isfinite(c) or c <= 0.0:
            raise ValueError(f"Source disruption cost for {s!r} must be finite and > 0, got {c}.")

    # Exact branch-and-bound minimum weighted hitting set
    best_cost = math.inf
    best_choice: tuple[str, ...] = ()

    def _search(idx: int, chosen: list[str], current_cost: float) -> None:
        nonlocal best_cost, best_choice
        if current_cost >= best_cost - 1e-12:
            return
        while idx < len(minimal_sets) and any(s in minimal_sets[idx] for s in chosen):
            idx += 1
        if idx == len(minimal_sets):
            best_cost = current_cost
            best_choice = tuple(sorted(chosen))
            return
        for s in sorted(minimal_sets[idx], key=lambda x: (costs[x], x)):
            chosen.append(s)
            _search(idx + 1, chosen, current_cost + costs[s])
            chosen.pop()

    _search(0, [], 0.0)
    return RobustnessRadiusResult(
        explanation_id=explanation_id,
        robustness_radius=float(best_cost),
        min_disruption_sources=best_choice,
        witness_count=len(raw_sets),
        unique_witness_sets=len(unique_sets),
    )


def budget_retained_explanations(
    explanations_witnesses: Mapping[str, Sequence[Sequence[str]]],
    budget: float,
    source_costs: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    """Return H_b = {h in H : r(h) <= b} with per-explanation robustness certificates."""
    if budget < 0.0:
        raise ValueError("Disruption budget must be >= 0.")
    radii = {
        h: compute_robustness_radius(h, w, source_costs=source_costs)
        for h, w in explanations_witnesses.items()
    }
    retained = [h for h, res in radii.items() if res.robustness_radius <= budget + 1e-12]
    return {
        "algorithm_id": "EG-ALG-09B",
        "algorithm_name": "ENTER-RCONSENSUS",
        "budget": float(budget),
        "retained_explanations": retained,
        "radii": {h: res.to_dict() for h, res in radii.items()},
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-10B — ENTER-REPCAP
# ---------------------------------------------------------------------------

def _max_clique_size(vertices: Sequence[str], adj: Mapping[str, set[str]]) -> tuple[int, tuple[str, ...]]:
    """Exact Bron-Kerbosch with pivoting for maximum clique."""
    if not vertices:
        return 0, ()
    best: list[str] = []

    def _bk(r: set[str], p: set[str], x: set[str]) -> None:
        nonlocal best
        if not p and not x:
            if len(r) > len(best):
                best = sorted(r)
            return
        if len(r) + len(p) <= len(best):
            return
        u = max(p | x, key=lambda v: len(adj[v] & p))
        for v in sorted(p - adj[u]):
            _bk(r | {v}, p & adj[v], x & adj[v])
            p = p - {v}
            x = x | {v}

    _bk(set(), set(vertices), set())
    return len(best), tuple(best)


def certified_independence_capacity(
    datasets: Sequence[str],
    pair_statuses: Mapping[tuple[str, str], str],
) -> dict[str, Any]:
    """EG-ALG-10B (ENTER-REPCAP): Exact lower and upper clique bounds L <= N* <= U.

    pair_statuses values should be one of:
      'VERIFIED_INDEPENDENT', 'UNKNOWN' (or 'UNKNOWN_DEPENDENCE'), 'DEPENDENT' (or 'KNOWN_OVERLAP').
    Unspecified pairs default to 'UNKNOWN'.
    """
    verts = sorted(dict.fromkeys(str(d) for d in datasets))
    norm_pairs: dict[tuple[str, str], str] = {}
    for (a, b), st in pair_statuses.items():
        if a == b:
            continue
        key = (min(str(a), str(b)), max(str(a), str(b)))
        norm_pairs[key] = str(st).upper()

    adj_v: dict[str, set[str]] = {v: set() for v in verts}
    adj_p: dict[str, set[str]] = {v: set() for v in verts}
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            u, v = verts[i], verts[j]
            st = norm_pairs.get((u, v), "UNKNOWN")
            if st == "VERIFIED_INDEPENDENT":
                adj_v[u].add(v)
                adj_v[v].add(u)
                adj_p[u].add(v)
                adj_p[v].add(u)
            elif st in {"UNKNOWN", "UNKNOWN_DEPENDENCE"}:
                adj_p[u].add(v)
                adj_p[v].add(u)
            # Dependent / overlap pairs appear in neither graph

    lower, lower_witness = _max_clique_size(verts, adj_v)
    upper, upper_witness = _max_clique_size(verts, adj_p)
    return {
        "algorithm_id": "EG-ALG-10B",
        "algorithm_name": "ENTER-REPCAP",
        "dataset_count": len(verts),
        "lower_bound": lower,
        "upper_bound": upper,
        "verified_clique_witness": list(lower_witness),
        "possible_clique_witness": list(upper_witness),
        "interval": [lower, upper],
        "pairwise_only_note": "Bounds pairwise independence under the registered criterion; joint independence requires an additional witness.",
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-16B — ENTER-CLAIM-MEET
# ---------------------------------------------------------------------------

def claim_ceiling_meet(
    policy_permissions: Mapping[str, Sequence[str]],
    universe: Sequence[str] | None = None,
) -> dict[str, Any]:
    """EG-ALG-16B (ENTER-CLAIM-MEET): C* = intersection of policy claim sets + minimal denial certificates."""
    if not policy_permissions:
        return {
            "algorithm_id": "EG-ALG-16B",
            "algorithm_name": "ENTER-CLAIM-MEET",
            "admissible_claims": [],
            "denial_certificates": {},
            "policy_count": 0,
            "experimental": True,
            "adr_005_quarantined": True,
            "bar_increment": BAR_INCREMENT,
        }
    sets = {name: frozenset(str(c) for c in claims) for name, claims in policy_permissions.items()}
    all_claims = sorted(frozenset(str(c) for c in universe) if universe is not None else frozenset().union(*sets.values()))
    admissible = sorted(frozenset.intersection(*sets.values()))
    denials = {
        q: sorted(policy for policy, allowed in sets.items() if q not in allowed)
        for q in all_claims
        if q not in admissible
    }
    return {
        "algorithm_id": "EG-ALG-16B",
        "algorithm_name": "ENTER-CLAIM-MEET",
        "admissible_claims": admissible,
        "denial_certificates": denials,
        "policy_count": len(sets),
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-17 — ENTER-EXCLUSION-CERT
# ---------------------------------------------------------------------------

def dependence_robust_exclusion_bound(
    alphas: Sequence[float],
    required_exclusions: int,
    weights: Sequence[float] | None = None,
    threshold: float | None = None,
) -> dict[str, Any]:
    """EG-ALG-17 (ENTER-EXCLUSION-CERT): Arbitrary-dependence Markov bound min(1, sum(w_j * alpha_j) / t)."""
    a = [float(x) for x in alphas]
    if not a:
        raise ValueError("alphas must be non-empty.")
    for x in a:
        if not (0.0 <= x <= 1.0):
            raise ValueError(f"Marginal error bound must be in [0, 1], got {x}.")
    if weights is None:
        w = [1.0] * len(a)
        t = float(required_exclusions)
    else:
        if len(weights) != len(a):
            raise ValueError("weights and alphas must have equal length.")
        w = [float(x) for x in weights]
        if any(x < 0.0 for x in w):
            raise ValueError("weights must be nonnegative.")
        t = float(threshold if threshold is not None else required_exclusions)
    if t <= 0.0:
        raise ValueError("Exclusion threshold must be > 0.")
    bound = min(1.0, sum(wj * aj for wj, aj in zip(w, a)) / t)
    return {
        "algorithm_id": "EG-ALG-17",
        "algorithm_name": "ENTER-EXCLUSION-CERT",
        "upper_bound": float(bound),
        "threshold": t,
        "marginal_bounds": a,
        "weights": w,
        "independence_assumed": False,
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-18 — ENTER-DEPENDENCE-LP
# ---------------------------------------------------------------------------

def exact_dependence_lp_bound(
    alphas: Sequence[float],
    required_exclusions: int | None = None,
    rule_fn: Callable[[tuple[int, ...]], int] | None = None,
) -> dict[str, Any]:
    """EG-ALG-18 (ENTER-DEPENDENCE-LP): Sharp worst-case false-exclusion probability & dual certificate.

    Solves primal max sum_z f(z) p_z s.t. sum_z p_z = 1, sum_z z_j p_z <= alpha_j, p_z >= 0,
    and explicitly verifies the dual certificate (lambda_0, lambda) independently of the solver.
    """
    a = [float(x) for x in alphas]
    m = len(a)
    if m == 0 or m > 12:
        raise ValueError(f"Exact 2^m LP supports 1 <= m <= 12 witnesses, got {m}.")
    if any(not (0.0 <= x <= 1.0) for x in a):
        raise ValueError("All marginal bounds must lie in [0, 1].")
    if rule_fn is None:
        if required_exclusions is None or required_exclusions < 1:
            raise ValueError("Specify required_exclusions >= 1 or a custom rule_fn.")
        k = int(required_exclusions)
        f = lambda z: 1 if sum(z) >= k else 0
    else:
        f = rule_fn

    patterns = list(itertools.product((0, 1), repeat=m))
    n = len(patterns)
    f_vec = np.array([float(f(z)) for z in patterns], dtype=float)
    z_mat = np.array(patterns, dtype=float)  # shape (2^m, m)

    # Primal: minimize -f^T p  s.t.  Z^T p <= alpha,  1^T p = 1, p >= 0
    res_p = linprog(
        c=-f_vec,
        A_ub=z_mat.T,
        b_ub=np.array(a, dtype=float),
        A_eq=np.ones((1, n), dtype=float),
        b_eq=np.array([1.0], dtype=float),
        bounds=(0.0, 1.0),
        method="highs",
    )
    if not res_p.success:
        raise RuntimeError(f"Primal LP failed: {res_p.message}")
    primal_val = float(-res_p.fun)

    # Dual: minimize lambda_0 + sum_j alpha_j lambda_j
    # s.t. -lambda_0 - sum_j z_j lambda_j <= -f(z) for all z, lambda_0 free, lambda_j >= 0
    c_dual = np.array([1.0] + a, dtype=float)
    a_dual = np.hstack([-np.ones((n, 1), dtype=float), -z_mat])
    b_dual = -f_vec
    bounds_dual = [(None, None)] + [(0.0, None)] * m
    res_d = linprog(c=c_dual, A_ub=a_dual, b_ub=b_dual, bounds=bounds_dual, method="highs")
    if not res_d.success:
        raise RuntimeError(f"Dual LP failed: {res_d.message}")

    lam0 = float(res_d.x[0])
    lam = [float(x) for x in res_d.x[1:]]
    dual_val = float(lam0 + sum(aj * lj for aj, lj in zip(a, lam)))

    # Independent dual feasibility check without trusting the optimizer
    lhs = lam0 + z_mat @ np.array(lam, dtype=float)
    dual_verified = bool(np.all(lhs >= f_vec - 1e-9) and all(x >= -1e-9 for x in lam))

    active_configs = {
        "".join(str(b) for b in patterns[i]): round(float(res_p.x[i]), 8)
        for i in range(n)
        if res_p.x[i] > 1e-9
    }
    return {
        "algorithm_id": "EG-ALG-18",
        "algorithm_name": "ENTER-DEPENDENCE-LP",
        "sharp_upper_bound": primal_val,
        "dual_upper_bound": dual_val,
        "dual_lambda_0": lam0,
        "dual_lambda": lam,
        "dual_certificate_verified": dual_verified,
        "worst_case_distribution": active_configs,
        "independence_assumed": False,
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }


# ---------------------------------------------------------------------------
# EG-ALG-19 — ENTER-JOINTSET
# ---------------------------------------------------------------------------

def joint_law_ambiguity_certificate(
    p: float,
    q: float,
    threshold: float | None = None,
) -> dict[str, Any]:
    """EG-ALG-19 (ENTER-JOINTSET): Exact Fréchet-Hoeffding binary joint bounds & threshold decision."""
    p_f, q_f = float(p), float(q)
    if not (0.0 <= p_f <= 1.0 and 0.0 <= q_f <= 1.0):
        raise ValueError(f"Marginal probabilities must lie in [0, 1], got p={p}, q={q}.")
    lower = max(0.0, p_f + q_f - 1.0)
    upper = min(p_f, q_f)
    width = min(p_f, q_f, 1.0 - p_f, 1.0 - q_f)
    decision: str | None = None
    if threshold is not None:
        t = float(threshold)
        if lower >= t - 1e-12:
            decision = "SUPPORT"
        elif upper < t - 1e-12:
            decision = "REFUSE"
        else:
            decision = "ABSTAIN"
    return {
        "algorithm_id": "EG-ALG-19",
        "algorithm_name": "ENTER-JOINTSET",
        "p": p_f,
        "q": q_f,
        "independence_product": p_f * q_f,
        "lower_bound": lower,
        "upper_bound": upper,
        "ambiguity_width": width,
        "threshold": threshold,
        "decision": decision,
        "experimental": True,
        "adr_005_quarantined": True,
        "bar_increment": BAR_INCREMENT,
    }

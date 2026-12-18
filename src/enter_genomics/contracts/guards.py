"""Permanent runtime scientific invariant guards (ENTER-SIS 3.1 / INV-012).

All guards raise ``ScientificInvariantError`` unconditionally via explicit
``if`` checks — never via bare ``assert`` — so every scientific restriction
remains active under ``python -O`` and ``python -OO``.
"""

from __future__ import annotations

import math
from typing import Iterable, Sequence


class ScientificInvariantError(ValueError):
    """Raised when a permanent scientific invariant is violated at runtime."""

    def __init__(self, rule_id: str, detail: str) -> None:
        self.rule_id = str(rule_id)
        self.detail = str(detail)
        super().__init__(f"[{self.rule_id}] {self.detail}")


def require_bar_increment_zero(bar_increment: int, *, rule_id: str = "INV-001") -> None:
    """Enforce the permanent BAR_INCREMENT == 0 lock."""
    if bar_increment != 0:
        raise ScientificInvariantError(
            rule_id=rule_id,
            detail=f"BAR_INCREMENT must equal 0; received {bar_increment!r}.",
        )


def require_disjoint(
    left: Iterable[str],
    right: Iterable[str],
    *,
    rule_id: str = "INV-DISJOINT",
    left_name: str = "left",
    right_name: str = "right",
) -> None:
    """Reject overlapping biological feature sets (e.g. AMP vs BARRIER leakage)."""
    overlap = sorted(set(left) & set(right))
    if overlap:
        raise ScientificInvariantError(
            rule_id=rule_id,
            detail=f"Overlapping features between {left_name} and {right_name}: {overlap}",
        )


def require_finite_observed(value: float | None, *, name: str, rule_id: str = "INV-002") -> float:
    """Reject None, NaN, or infinite values where an observed finite scalar is required."""
    if value is None or not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ScientificInvariantError(
            rule_id=rule_id,
            detail=f"{name} must be a finite numeric value; received {value!r} (MISS != 0.0).",
        )
    fval = float(value)
    if not math.isfinite(fval):
        raise ScientificInvariantError(
            rule_id=rule_id,
            detail=f"{name} must be finite; received {fval!r}.",
        )
    return fval


def require_complete_panel(
    expected_features: Sequence[str],
    observed_features: Iterable[str],
    *,
    rule_id: str = "INV-PANEL-COMPLETE",
) -> None:
    """Reject partial-panel transfer masquerading as complete-panel evaluation."""
    expected = list(expected_features)
    observed = set(observed_features)
    missing = [f for f in expected if f not in observed]
    if missing:
        raise ScientificInvariantError(
            rule_id=rule_id,
            detail=(
                f"Incomplete feature panel: {len(expected) - len(missing)}/{len(expected)} "
                f"available; missing={missing}. Classify as PARTIAL_FEATURE_TRANSFER."
            ),
        )

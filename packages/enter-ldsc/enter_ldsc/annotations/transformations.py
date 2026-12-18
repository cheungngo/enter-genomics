"""Smooth raised-cosine transition window with explicit Lipschitz bound pi/2 (AT-FORM-009..011)."""
from __future__ import annotations
import math

RAISED_COSINE_LIPSCHITZ_BOUND: float = math.pi / 2.0


def raised_cosine_window(u: float) -> float:
    """Dimensionless raised-cosine transition on [0, 1] satisfying |f(u)-f(v)| <= (pi/2)|u-v|."""
    if not math.isfinite(u):
        raise ValueError("u must be finite.")
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    return 0.5 * (1.0 - math.cos(math.pi * u))


def hard_threshold(x: float, threshold: float) -> float:
    """Discontinuous hard threshold H_t(x) with unit jump at x = threshold."""
    if not math.isfinite(x) or not math.isfinite(threshold):
        raise ValueError("x and threshold must be finite.")
    return 1.0 if x >= threshold else 0.0

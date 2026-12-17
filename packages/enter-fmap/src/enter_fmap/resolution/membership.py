"""Original representation membership preservation checks (RES-INV-005)."""

from __future__ import annotations

from typing import Sequence


def verify_original_membership_preserved(
    original_members: Sequence[str],
    reported_members: Sequence[str],
) -> dict[str, object]:
    """Verify no original candidate/isoform/layer identity was silently dropped."""
    orig = set(original_members)
    rep = set(reported_members)
    missing = sorted(orig - rep)
    if not orig:
        raise ValueError("original_members must be non-empty.")
    return {
        "preserved": len(missing) == 0,
        "original_count": len(orig),
        "reported_count": len(rep),
        "missing_members": missing,
    }

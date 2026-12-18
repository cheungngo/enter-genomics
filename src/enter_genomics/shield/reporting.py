"""Offline Scientific Companion report renderer for ENTER-SHIELD (Section 29-30)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from enter_genomics.version import BAR_INCREMENT


def render_shield_report(target: str | Path, *, mode: str = "grounded") -> str:
    p = Path(target)
    data: dict[str, Any] = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"target": str(target)}
    origin = str(data.get("study_origin", "Synthetic validation"))
    lines = [
        "# ENTER-SHIELD Scientific Assessment",
        "",
        f"Study origin: {origin}",
        "Scientific status: Experimental (quarantined under ADR-005)",
        f"Report mode: {mode}",
        f"BAR_INCREMENT = {BAR_INCREMENT}",
        "",
        "## 1. Standing Boundaries",
        "- Matrix identity does not establish numerical or empirical reference validity.",
        "- Local genetic covariance is preserved separately from weakly identified local correlations.",
        "- Network module enrichment and connector centrality do not establish individual gene effectors.",
        "- Feature-distribution similarity does not establish cross-population prediction portability.",
        "- Statistical LD discrepancy does not uniquely prove an allele flip or data defect.",
        "- No automatic causal or clinical promotion is permitted.",
    ]
    return "\n".join(lines) + "\n"

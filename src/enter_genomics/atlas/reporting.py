"""Deterministic offline Scientific Companion reporting for ENTER-ATLAS (grounded & plain modes)."""
from __future__ import annotations

from enter_genomics.atlas.audits import _load_json_target


def render_atlas_report(target: str, *, mode: str = "grounded") -> str:
    data = _load_json_target(target)
    prog = data.get("research_program_id", "ATLAS-UNKNOWN")
    ev_id = data.get("evidence_id", "UNKNOWN")
    origin = data.get("data_origin", "unknown")
    if mode == "plain":
        return (
            f"# Plain-Language Atlas Summary ({ev_id})\n\n"
            "The available measurements suggest an association in a particular area or cell population.\n\n"
            "However, the measurements and the computational processing do not establish which individual "
            "cell population is causally responsible for the association.\n\n"
            "Some features were not measured. Their absence does not mean that the corresponding biological "
            "activity was absent.\n\n"
            f"Data origin: `{origin}`. The findings remain experimental (`BAR_INCREMENT = 0`).\n"
        )
    return (
        f"# ENTER-ATLAS Scientific Companion Report ({ev_id})\n\n"
        f"- **Research program:** `{prog}`\n"
        f"- **Data origin:** `{origin}`\n"
        "- **Scientific status:** `EXPERIMENTAL` (ADR-005 quarantined, non-promotable)\n"
        "- **Standing invariant:** `BAR_INCREMENT = 0`\n\n"
        "## Spatial localization & measurement assessment\n\n"
        "Observed zeros remain distinct from missing or unassayed features. Combined regional significance "
        "and regional mean-effect uncertainty remain separate statistical targets. Unique biological "
        "attribution, independent genetic replication, and causal or clinical promotion have not been established.\n"
    )

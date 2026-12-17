"""Section 27 & MR-450/MR-451: Self-contained offline Scientific Companion v2 (16 sections, Grounded/Develop/Plain, pure SVG)."""

from __future__ import annotations

import html
from typing import Any

import numpy as np


def _scatter_svg(gamma: np.ndarray, Gamma: np.ndarray, slope: float | None) -> str:
    if gamma.size == 0:
        return "<p>No harmonized instruments available for scatter plot.</p>"
    xmin, xmax = float(np.min(gamma)), float(np.max(gamma))
    ymin, ymax = float(np.min(Gamma)), float(np.max(Gamma))
    pad_x = max(0.05, 0.15 * (xmax - xmin))
    pad_y = max(0.05, 0.15 * (ymax - ymin))
    x0, x1 = min(0.0, xmin - pad_x), max(0.0, xmax + pad_x)
    y0, y1 = min(0.0, ymin - pad_y), max(0.0, ymax + pad_y)

    def sx(v: float) -> float:
        return 60.0 + (v - x0) / max(x1 - x0, 1e-9) * 540.0

    def sy(v: float) -> float:
        return 280.0 - (v - y0) / max(y1 - y0, 1e-9) * 230.0

    pts = "".join(
        f'<circle cx="{sx(float(g)):.1f}" cy="{sy(float(G)):.1f}" r="4" fill="#0d9488"/>'
        for g, G in zip(gamma, Gamma)
    )
    line_svg = ""
    if slope is not None and np.isfinite(slope):
        lx1, ly1 = sx(x0), sy(slope * x0)
        lx2, ly2 = sx(x1), sy(slope * x1)
        line_svg = f'<line x1="{lx1:.1f}" y1="{ly1:.1f}" x2="{lx2:.1f}" y2="{ly2:.1f}" stroke="#0f172a" stroke-width="2"/>'

    return (
        '<svg viewBox="0 0 640 320" width="100%" role="img" aria-label="Instrument scatter plot">'
        f'<line x1="60" y1="{sy(0.0):.1f}" x2="600" y2="{sy(0.0):.1f}" stroke="#cbd5e1" stroke-width="1"/>'
        f'<line x1="{sx(0.0):.1f}" y1="30" x2="{sx(0.0):.1f}" y2="280" stroke="#cbd5e1" stroke-width="1"/>'
        f"{line_svg}{pts}"
        '<text x="330" y="308" text-anchor="middle" font-size="13" fill="#475569">Exposure association (gamma_hat)</text>'
        '<text x="18" y="155" text-anchor="middle" font-size="13" fill="#475569" transform="rotate(-90 18 155)">Outcome association (Gamma_hat)</text>'
        "</svg>"
    )


def _forest_svg(estimator_results: dict[str, Any]) -> str:
    rows: list[tuple[str, float, float | None, float | None]] = []
    for name, rec in estimator_results.items():
        eff = rec.get("effect", {})
        if isinstance(eff, dict) and eff.get("status") == "OBSERVED":
            val = float(eff["value"])
            cs = rec.get("confidence_set", {})
            lo = hi = None
            if cs.get("kind") == "bounded_interval" and cs.get("intervals"):
                lo, hi = float(cs["intervals"][0][0]), float(cs["intervals"][0][1])
            rows.append((name, val, lo, hi))
    if not rows:
        return "<p>No observed point estimates available for forest plot.</p>"

    vals = [r[1] for r in rows] + [r[2] for r in rows if r[2] is not None] + [r[3] for r in rows if r[3] is not None] + [0.0]
    lo_x, hi_x = min(vals) - 0.1, max(vals) + 0.1

    def sx(v: float) -> float:
        return 170.0 + (v - lo_x) / max(hi_x - lo_x, 1e-9) * 410.0

    h = 46 + len(rows) * 34
    elems = [f'<line x1="{sx(0.0):.1f}" y1="20" x2="{sx(0.0):.1f}" y2="{h - 20}" stroke="#94a3b8" stroke-dasharray="4 3"/>']
    for i, (name, val, lo, hi) in enumerate(rows):
        y = 38 + i * 34
        elems.append(f'<text x="158" y="{y + 4}" text-anchor="end" font-size="13" fill="#0f172a">{html.escape(name)}</text>')
        if lo is not None and hi is not None:
            elems.append(f'<line x1="{sx(lo):.1f}" y1="{y}" x2="{sx(hi):.1f}" y2="{y}" stroke="#0d9488" stroke-width="2.5"/>')
        elems.append(f'<circle cx="{sx(val):.1f}" cy="{y}" r="4.5" fill="#0f172a"/>')
        elems.append(f'<text x="590" y="{y + 4}" font-size="12" fill="#475569">{val:.3f}</text>')
    return f'<svg viewBox="0 0 640 {h}" width="100%" role="img" aria-label="Method forest plot">{"".join(elems)}</svg>'


def _closure_bars_svg(closure_ledger: dict[str, Any] | None) -> str:
    if not closure_ledger or not closure_ledger.get("operational_checks"):
        return "<p>Operational closure checks not provided.</p>"
    checks = closure_ledger["operational_checks"]
    h = 26 + len(checks) * 32
    elems = []
    for i, chk in enumerate(checks):
        y = 22 + i * 32
        comp = int(chk.get("completed", 0))
        tot = max(1, int(chk.get("total", 1)))
        frac = min(1.0, comp / tot)
        fill = "#0d9488" if frac >= 1.0 else "#dc2626"
        elems.append(f'<text x="230" y="{y + 13}" text-anchor="end" font-size="13" fill="#0f172a">{html.escape(str(chk["label"]))}</text>')
        elems.append(f'<rect x="242" y="{y}" width="260" height="16" fill="#e2e8f0"/>')
        elems.append(f'<rect x="242" y="{y}" width="{260 * frac:.1f}" height="16" fill="{fill}"/>')
        elems.append(f'<text x="514" y="{y + 13}" font-size="12" fill="#334155">{comp} / {tot} ({html.escape(str(chk["status"]))})</text>')
    return f'<svg viewBox="0 0 640 {h}" width="100%" role="img" aria-label="Operational closure checks">{"".join(elems)}</svg>'


def render_scientific_companion(
    *,
    study_id: str,
    estimand: dict[str, Any],
    identification: dict[str, Any],
    estimator_results: dict[str, Any],
    assumptions: dict[str, Any],
    sensitivity: dict[str, Any],
    strobe: dict[str, Any],
    gamma: np.ndarray | None = None,
    Gamma: np.ndarray | None = None,
    closure_ledger: dict[str, Any] | None = None,
    evidence_graph: dict[str, Any] | None = None,
    covariance: dict[str, Any] | None = None,
    execution_plan: dict[str, Any] | None = None,
) -> str:
    """Render offline static HTML Scientific Companion v2 (16 sections, Grounded/Develop/Plain, zero JS)."""
    ivw_res = estimator_results.get("ivw", {})
    slope = None
    if isinstance(ivw_res.get("effect"), dict) and ivw_res["effect"].get("status") == "OBSERVED":
        slope = float(ivw_res["effect"]["value"])

    scatter = _scatter_svg(gamma, Gamma, slope) if (gamma is not None and Gamma is not None) else "<p>Scatter plot omitted.</p>"
    forest = _forest_svg(estimator_results)
    closure_svg = _closure_bars_svg(closure_ledger)

    est_rows = []
    for name, rec in estimator_results.items():
        eff = rec.get("effect", {})
        eff_str = f"{eff['value']:.4f}" if eff.get("status") == "OBSERVED" else f"MISSING ({eff.get('reason')})"
        se = rec.get("standard_error", {})
        se_str = f"{se['value']:.4f}" if se.get("status") == "OBSERVED" else "MISSING"
        pv = rec.get("p_value", {})
        p_str = f"{pv['value']:.3e}" if pv.get("status") == "OBSERVED" else "MISSING"
        cset = rec.get("confidence_set", {}).get("kind", "unavailable")
        ident = rec.get("identification", "unknown")
        impl = rec.get("implementation_kind", "unknown")
        est_rows.append(
            f"<tr><td>{html.escape(name)}</td><td>{html.escape(str(impl))}</td><td>{html.escape(eff_str)}</td>"
            f"<td>{html.escape(se_str)}</td><td>{html.escape(p_str)}</td>"
            f"<td>{html.escape(str(cset))}</td><td>{html.escape(str(ident))}</td></tr>"
        )

    strobe_rows = [
        f"<tr><td>{item['item_number']}</td><td>{html.escape(item['title'])}</td>"
        f"<td>{html.escape(item['status'])}</td><td>{html.escape(item['evidence_source'])}</td></tr>"
        for item in strobe.get("items", [])
    ]

    oblig_rows = []
    if closure_ledger and closure_ledger.get("obligations"):
        for ob in closure_ledger["obligations"]:
            oblig_rows.append(
                f"<tr><td><code>{html.escape(ob['obligation_id'])}</code></td><td>{html.escape(ob['kind'])}</td>"
                f"<td>{html.escape(ob['status'])}</td><td>{html.escape(ob['statement'])}</td></tr>"
            )

    ident_status = str(identification.get("status", "unknown"))
    cov_origin = str((covariance or {}).get("origin", "unknown"))
    ev_summary = evidence_graph or {}
    mode_label = str((execution_plan or {}).get("study_mode", "unspecified"))

    plain_text = (
        "The genetic information is consistent with a possible effect of the exposure on the outcome under "
        "the declared instrumental-variable assumptions. However, the same association pattern could also "
        "be explained by genetic variants influencing the outcome through other pathways or unverified sample "
        "overlap. The current analysis cannot fully distinguish these possibilities."
        if ident_status == "identified_under_assumptions"
        else "The available genetic instruments do not adequately identify the target causal effect. "
        "Numerical estimates, if present, should not be interpreted as causal evidence."
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ENTER-MR Scientific Companion v2 — {html.escape(study_id)}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; color: #0f172a; background: #ffffff; max-width: 980px; margin: 40px auto; padding: 0 24px; line-height: 1.6; }}
h1, h2 {{ color: #0f172a; }}
h1 {{ border-bottom: 2px solid #0f172a; padding-bottom: 12px; }}
h2 {{ margin-top: 36px; border-top: 1px solid #cbd5e1; padding-top: 14px; font-size: 20px; }}
table {{ width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 14px; }}
th, td {{ text-align: left; padding: 7px 10px; border-bottom: 1px solid #cbd5e1; vertical-align: top; }}
th {{ border-top: 2px solid #0f172a; border-bottom: 1px solid #0f172a; color: #334155; }}
code {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 13px; }}
.note {{ border-left: 3px solid #0d9488; padding-left: 14px; color: #334155; }}
</style>
</head>
<body>
<h1>ENTER-MR Scientific Companion v2: {html.escape(study_id)}</h1>
<p class="note"><strong>Standing invariants:</strong> <code>BAR_INCREMENT = 0</code> · <code>MISS != 0.0</code> · Execution mode: <code>{html.escape(mode_label)}</code> · Numerical estimation does not authorize causal interpretation.</p>

<h2>01–03. Grounded — Study Overview, Causal Question &amp; Estimand</h2>
<p><strong>Exposure:</strong> {html.escape(str(estimand.get('exposure_id')))} ({html.escape(str(estimand.get('exposure_unit')))}) → <strong>Outcome:</strong> {html.escape(str(estimand.get('outcome_id')))} ({html.escape(str(estimand.get('outcome_unit')))})</p>
<p><strong>Estimand kind:</strong> <code>{html.escape(str(estimand.get('estimand_kind')))}</code> · <strong>Population:</strong> {html.escape(str(estimand.get('population_id')))} · <strong>Time horizon:</strong> {html.escape(str(estimand.get('time_horizon')))}</p>

<h2>04–07. Grounded — Provenance, Harmonization &amp; Sample Overlap Covariance</h2>
<p><strong>Covariance origin:</strong> <code>{html.escape(cov_origin)}</code> · <strong>Verified independence:</strong> <code>{html.escape(str((covariance or {}).get('verified_independence', False)))}</code></p>

<h2>08–09. Grounded — Instrument Strength &amp; Identification Geometry</h2>
<p><strong>Identification status:</strong> <code>{html.escape(ident_status)}</code> · <strong>Rank report:</strong> <code>{html.escape(str(identification.get('rank_report', {})))}</code></p>

<h2>10–11. Grounded — Classical, Robust &amp; Reference Estimators</h2>
<table>
<thead><tr><th>Method</th><th>Implementation</th><th>Effect</th><th>SE</th><th>P-value</th><th>Confidence Set</th><th>Identification</th></tr></thead>
<tbody>{''.join(est_rows)}</tbody>
</table>
{forest}
{scatter}

<h2>12–14. Develop — Weak-IV Sets, Pleiotropy Frontier &amp; Competing Explanations</h2>
<p><strong>Method-indexed assumptions:</strong> <code>{html.escape(str(list(assumptions.get('methods', assumptions).keys())))}</code></p>
<p><strong>Sensitivity &amp; observational equivalence (non-confidence regions):</strong> <code>{html.escape(str(sensitivity))}</code></p>

<h2>15. Independent Evidence Ledger (Estimator Multiplicity != Replication)</h2>
<p><strong>Estimators:</strong> {html.escape(str(ev_summary.get('n_estimators', len(estimator_results))))} · <strong>GWAS sources:</strong> {html.escape(str(ev_summary.get('n_GWAS_sources', 0)))} · <strong>External replications:</strong> {html.escape(str(ev_summary.get('n_external_replications', 0)))}</p>

<h2>16. Identification Closure Ledger &amp; Open Causal Obligations</h2>
<p>Progress bars track enumerable operational checks only. Intrinsically unresolved causal assumptions are displayed separately and never converted to a causal certainty percentage.</p>
{closure_svg}
<table>
<thead><tr><th>ID</th><th>Kind</th><th>Status</th><th>Statement</th></tr></thead>
<tbody>{''.join(oblig_rows)}</tbody>
</table>

<h2>Plain-Language Summary</h2>
<p>{html.escape(plain_text)}</p>

<h2>STROBE-MR Transparent Reporting Crosswalk (20 Items — Not a Validity Score)</h2>
<table>
<thead><tr><th>#</th><th>Item</th><th>Status</th><th>Evidence Source</th></tr></thead>
<tbody>{''.join(strobe_rows)}</tbody>
</table>
</body>
</html>
"""

"""Offline ENTER Scientific Companion report generator (EG-023 / EG-718 / 24 sections / 3 modes)."""

from __future__ import annotations

import html
import json
from typing import Any

from enter_genomics.version import BAR_INCREMENT, ENTER_SIS_VERSION, __version__

COMPANION_SECTIONS: tuple[tuple[str, str], ...] = (
    ("01", "Overview"),
    ("02", "Registered Scientific Questions"),
    ("03", "Data Sources and Cohorts"),
    ("04", "Measurement Validity"),
    ("05", "Variant Universes and LD"),
    ("06", "Genetic Architecture"),
    ("07", "Gene Association"),
    ("08", "Pathway and Annotation Evidence"),
    ("09", "Molecular Prediction"),
    ("10", "TWAS and Fine-Mapping"),
    ("11", "Colocalization"),
    ("12", "Causal Identification"),
    ("13", "Mendelian Randomization"),
    ("14", "Multi-Omic Integration"),
    ("15", "Donor-Aware Evidence"),
    ("16", "Spatial and Longitudinal Context"),
    ("17", "Sensitivity Analyses"),
    ("18", "Competing Explanations"),
    ("19", "Contradictions"),
    ("20", "Independent Evidence"),
    ("21", "Reference Validation"),
    ("22", "Statistical Calibration"),
    ("23", "Open Scientific Obligations"),
    ("24", "Reproducibility and Provenance"),
)


def build_companion_model(bundle_data: dict[str, Any], *, mode: str = "grounded") -> dict[str, Any]:
    """Build mode-specific narrative model while keeping all numeric results byte-identical (EG-MT-009)."""
    if mode not in {"grounded", "develop", "plain"}:
        raise ValueError(f"Unsupported companion mode: {mode!r}")
    study = bundle_data.get("plan", {})
    ledgers = bundle_data.get("ledgers", {})
    evidence = bundle_data.get("evidence", {})
    indep = evidence.get("graph", {}).get("independence_summary", {})
    contradictions = evidence.get("contradictions", [])
    obligations = evidence.get("open_obligations", [])
    abstentions = bundle_data.get("abstentions", [])
    exec_mode = str(study.get("mode", "synthetic_validation"))

    # Automatic proposal / non-empirical banner (EG-718)
    proposal_banner: str | None = None
    if exec_mode in {"synthetic_validation", "abstract_contract_validation", "experimental_research"}:
        proposal_banner = (
            f"PROPOSAL / NON-EMPIRICAL EXECUTION BANNER (EG-718): execution_mode={exec_mode}. "
            f"Results are quarantined for contract or synthetic verification only; BAR_INCREMENT = {BAR_INCREMENT}."
        )

    if mode == "grounded":
        narrative = (
            f"Study {study.get('study_id')} executed {len(ledgers.get('execution', []))} registered tasks across "
            f"{indep.get('independent_primary_datasets', 0)} independent primary dataset(s). "
            f"Causal identification remains model-conditional and independent clinical evidence is NOT_EVALUATED (BAR_INCREMENT={BAR_INCREMENT})."
        )
    elif mode == "develop":
        narrative = (
            f"Exploratory view for {study.get('study_id')}: {len(contradictions)} contradiction(s) and "
            f"{len(obligations)} open scientific obligation(s) require resolution prior to confirmatory interpretation. "
            "Experimental diagnostics are quarantined under ADR-005."
        )
    else:
        narrative = (
            f"Multiple analyses in {study.get('study_id')} examine related genetic data. "
            "Shared inputs do not count as independent replication, and statistical association does not prove causality."
        )

    return {
        "companion_version": __version__,
        "sis_target": ENTER_SIS_VERSION,
        "mode": mode,
        "bar_increment": BAR_INCREMENT,
        "study_id": study.get("study_id"),
        "title": study.get("title"),
        "plan_digest": study.get("plan_digest"),
        "proposal_banner": proposal_banner,
        "narrative_summary": narrative,
        "numerical_results": ledgers.get("statistical", []),
        "independence_summary": indep,
        "abstentions": abstentions,
        "contradictions": contradictions,
        "open_obligations": obligations,
        "sections": [{"number": num, "title": title} for num, title in COMPANION_SECTIONS],
    }


def render_companion_html(bundle_data: dict[str, Any], *, mode: str = "grounded") -> str:
    model = build_companion_model(bundle_data, mode=mode)
    esc = html.escape
    study_id = esc(str(model.get("study_id", "UNKNOWN")))
    title = esc(str(model.get("title", "ENTER-Genomics Study")))
    plan_digest = esc(str(model.get("plan_digest", "")))
    indep = model["independence_summary"]
    banner_html = ""
    if model.get("proposal_banner"):
        banner_html = f'<div class="banner">{esc(str(model["proposal_banner"]))}</div>'

    stat_rows = []
    for r in model["numerical_results"]:
        stat_rows.append(
            f"<tr><td>{esc(str(r.get('engine')))}</td>"
            f"<td><code>{esc(str(r.get('method_id')))}</code></td>"
            f"<td>{esc(str(r.get('observation_state')))}</td>"
            f"<td>{esc(str(r.get('identification_state')))}</td>"
            f"<td><code>{esc(json.dumps(r.get('value'), sort_keys=True))}</code></td></tr>"
        )
    stat_table = "\n".join(stat_rows) or "<tr><td colspan='5'>No statistical results executed.</td></tr>"
    sec_nav = "\n".join(
        f"<li><a href='#sec-{num}'>{num} {esc(name)}</a></li>"
        for num, name in COMPANION_SECTIONS
    )
    contra_items = "\n".join(
        f"<li><strong>{esc(str(c.get('category')))}</strong> ({esc(str(c.get('entity_id')))}): {esc(str(c.get('summary')))}</li>"
        for c in model["contradictions"]
    ) or "<li>None recorded.</li>"
    obl_items = "\n".join(
        f"<li>{esc(str(o))}</li>" for o in model["open_obligations"]
    ) or "<li>None recorded.</li>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ENTER-Genomics Scientific Companion — {study_id}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; color: #0f172a; background: #fff; max-width: 1080px; margin: 0 auto; padding: 32px 24px; line-height: 1.55; }}
h1 {{ font-size: 28px; margin: 0 0 8px; }}
h2 {{ font-size: 20px; margin: 32px 0 12px; border-top: 1px solid #cbd5e1; padding-top: 16px; }}
.meta {{ font-family: ui-monospace, monospace; font-size: 13px; color: #475569; margin-bottom: 16px; }}
.banner {{ background: #fef3c7; border-left: 4px solid #d97706; padding: 12px 16px; margin: 16px 0; font-size: 13.5px; color: #92400e; }}
.nav {{ columns: 3; list-style: none; padding: 0; font-size: 13px; }}
.nav li {{ margin-bottom: 4px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; margin-top: 12px; }}
th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }}
th {{ border-top: 2px solid #0f172a; border-bottom: 2px solid #0f172a; font-family: ui-monospace, monospace; font-size: 12px; }}
code {{ font-family: ui-monospace, monospace; font-size: 12.5px; }}
</style>
</head>
<body>
<h1>ENTER-Genomics Scientific Companion — {title}</h1>
<div class="meta">Study: {study_id} | Mode: {esc(mode)} | ENTER-SIS {ENTER_SIS_VERSION} | Plan Digest: {plan_digest[:16]} | BAR_INCREMENT = {BAR_INCREMENT} | Offline Static Report</div>
{banner_html}

<h2 id="sec-01">01 Overview &amp; Study Readiness</h2>
<p>{esc(model["narrative_summary"])}</p>
<p><strong>Independent Primary Datasets:</strong> {indep.get("independent_primary_datasets", 0)} | <strong>Unknown Dependence Pairs:</strong> {indep.get("unknown_dependence_pairs", 0)} | <strong>Total Analysis Methods:</strong> {indep.get("total_analysis_methods", 0)} | <strong>Abstentions:</strong> {len(model["abstentions"])} | <strong>Causal Assumptions:</strong> UNRESOLVED | <strong>Clinical Evidence:</strong> NOT_EVALUATED | <strong>BAR_INCREMENT:</strong> {BAR_INCREMENT}</p>

<h2>Navigation (24 Registered Companion Sections)</h2>
<ul class="nav">{sec_nav}</ul>

<h2 id="sec-06">06–16 Executed Engine Results (Statistical Ledger L3)</h2>
<table>
<thead><tr><th>Engine</th><th>Method</th><th>Observation</th><th>Identification</th><th>Value</th></tr></thead>
<tbody>{stat_table}</tbody>
</table>

<h2 id="sec-19">19 Contradictions</h2>
<ul>{contra_items}</ul>

<h2 id="sec-23">23 Open Scientific Obligations</h2>
<ul>{obl_items}</ul>

<h2 id="sec-24">24 Reproducibility &amp; Provenance</h2>
<p>Frozen plan SHA-256: <code>{plan_digest}</code>. All numeric values are invariant across Grounded, Develop, and Plain reporting modes.</p>
</body>
</html>
"""


def render_resolve_report(evidence_data: dict[str, Any], *, mode: str = "grounded") -> str:
    """Render deterministic grounded or plain-language ENTER-RESOLVE assessment report (Section 22)."""
    if mode not in {"grounded", "plain"}:
        raise ValueError(f"Unsupported resolve report mode: {mode!r}")
    prog_id = evidence_data.get("research_program_id", "UNKNOWN")
    ident = evidence_data.get("identification", {})
    obs = evidence_data.get("observation", {})
    res = evidence_data.get("resolution", {})
    cert = evidence_data.get("certification", {})
    gov = evidence_data.get("governance", {})
    compat = ident.get("compatible_explanations", [])

    if mode == "plain":
        return (
            "## Resolution assessment (plain language)\n\n"
            "The available information is consistent with more than one explanation.\n\n"
            "The analysis does not establish which explanation is correct or whether one observation causes another.\n\n"
            "Some measurements were unavailable. Their absence does not count as evidence that an effect is absent.\n\n"
            "The result remains experimental.\n"
        )

    lines = [
        "## Resolution assessment",
        "",
        f"Research program: {prog_id}",
        f"Status: {'EXPERIMENTAL' if gov.get('experimental', True) else 'STABLE'}",
        f"Resolution status: {res.get('status', 'not_assessed')}",
        f"Compatible explanations ({len(compat)}): {', '.join(compat) if compat else 'none recorded'}",
        f"Missingness preserved: {obs.get('missingness_preserved', True)}",
        f"Original membership preserved: {obs.get('original_membership_preserved', True)}",
        f"Certified claims: {', '.join(cert.get('certified_claims', [])) or 'none'}",
        f"Promotable: {gov.get('promotable', False)}",
        f"BAR_INCREMENT = {gov.get('bar_increment', BAR_INCREMENT)}.",
        "",
    ]
    return "\n".join(lines)

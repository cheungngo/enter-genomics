"""Offline grounded Markdown report generator (GATE-017)."""

from __future__ import annotations

from enter_fmap.contracts.evidence import EvidenceBundle
from enter_fmap.contracts.verification import VerificationReport


def render_markdown_report(bundle: EvidenceBundle, verification: VerificationReport) -> str:
    lines = [
        f"# ENTER-FMAP Evidence Report: `{bundle.result_id}`",
        "",
        f"- **Engine:** {bundle.engine} `{bundle.engine_version}` (schema `{bundle.schema_version}`)",
        f"- **Evidence origin:** `{bundle.evidence_origin.value}`",
        f"- **Method:** `{bundle.method.id}` (`{bundle.method.status.value}`, implementation_verified=`{bundle.method.implementation_verified}`)",
        f"- **Execution status:** `{bundle.execution_status.value}`",
        f"- **Verification passed:** `{verification.passed}` (`BAR_INCREMENT = {bundle.governance.bar_increment}`)",
        "",
        "## Five Independently Evaluated Dimensions",
        "",
        "| Dimension | Status / Value |",
        "|---|---|",
        f"| Numerical validity | `{bundle.numerical_assessment.status}` (scientific_compatibility=`{bundle.numerical_assessment.scientific_compatibility_status}`) |",
        f"| Identification | `{bundle.identification.status.value}` (point_identified=`{bundle.identification.point_identified}`) |",
        f"| Calibration | `{bundle.calibration.status.value}` (coverage_guarantee=`{bundle.calibration.coverage_guarantee}`) |",
        f"| Certification | `{bundle.certification_decision.value}` ({len(bundle.certified_claims)} certificates) |",
        f"| Governance | experimental=`{bundle.governance.experimental}`, promotable=`{bundle.governance.promotable}`, causal=`{bundle.governance.causal_promotion}`, clinical=`{bundle.governance.clinical_promotion}` |",
        "",
        "## Verification Checks",
        "",
    ]
    for chk in verification.checks:
        state = "PASS" if chk.passed else "FAIL"
        lines.append(f"- `{chk.gate_id}` [{state}]: {chk.detail}")
    if verification.warnings:
        lines.extend(["", "## Warnings", ""])
        for w in verification.warnings:
            lines.append(f"- {w}")
    return "\n".join(lines) + "\n"

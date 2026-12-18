"""AST and claims governance linter for ENTER-Genomics (Gate M / EG-024 / EG-710)."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any


def lint_ast_tree(target: Path) -> dict[str, Any]:
    """Scan Python files for BAR_INCREMENT mutation and silent zero-coercion patterns."""
    violations: list[dict[str, Any]] = []
    files_scanned = 0
    paths = [target] if target.is_file() else sorted(target.rglob("*.py"))
    for py_file in paths:
        if any(part in {"__pycache__", ".git", ".pytest_cache"} for part in py_file.parts):
            continue
        files_scanned += 1
        try:
            src = py_file.read_text(encoding="utf-8")
            tree = ast.parse(src, filename=str(py_file))
        except Exception as exc:
            violations.append({"file": str(py_file), "line": 0, "rule": "PARSE_ERROR", "detail": str(exc)})
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name) and tgt.id == "BAR_INCREMENT":
                        if isinstance(node.value, ast.Constant) and node.value.value != 0:
                            violations.append({
                                "file": str(py_file),
                                "line": node.lineno,
                                "rule": "BAR_INCREMENT_NONZERO",
                                "detail": f"BAR_INCREMENT assigned {node.value.value!r} != 0",
                            })
    return {"files_scanned": files_scanned, "violations": violations, "ok": len(violations) == 0}


FORBIDDEN_CLAIM_PATTERNS = (
    (re.compile(r"\bproves?\s+causality\b", re.I), "CAUSAL_OVERCLAIM", "Candidate causal signal under stated assumptions"),
    (re.compile(r"\bclinical\s+efficacy\s+proven\b", re.I), "CLINICAL_OVERCLAIM", "Clinical efficacy not evaluated"),
    (re.compile(r"\bBAR_INCREMENT\s*=\s*[1-9]\b"), "BAR_INCREMENT_VIOLATION", "BAR_INCREMENT = 0"),
    (re.compile(r"\bmissing\s+values?\s+replaced\s+with\s+0(?:\.0)?\b", re.I), "MISSINGNESS_ZERO_COERCION", "Typed missingness preserved (MISS != 0.0)"),
    (re.compile(r"\bindependent\s+replication\s+across\s+\d+\s+methods?\b", re.I), "METHOD_COUNT_AS_REPLICATION", "Methodological triangulation within shared data"),
    (re.compile(r"\bconfirmed\s+mechanism\b", re.I), "UNSUPPORTED_MECHANISM_CLAIM", "Observed association"),
    (re.compile(r"\bproven\s+causal\s+target\b", re.I), "PROVEN_CAUSAL_TARGET_OVERCLAIM", "Candidate target under stated assumptions"),
    (re.compile(r"\bindependently\s+replicated\b", re.I), "UNVERIFIED_INDEPENDENT_REPLICATION", "Cross-cohort consistency, unless independence verified"),
    (re.compile(r"\bno\s+genetic\s+effect\b", re.I), "NULL_AS_NO_EFFECT", "No statistically supported effect detected"),
    (re.compile(r"\bno\s+expression\b", re.I), "UNDETECTED_AS_ZERO_EXPRESSION", "Undetected under this assay"),
    (re.compile(r"\bdrug\s+exposure\s+index\b", re.I), "EXPRESSION_AS_DRUG_EXPOSURE", "Expression-derived exploratory index"),
    (re.compile(r"\bBBB\s+mature\b", re.I), "BBB_MATURITY_OVERCLAIM", "No evidence of lower measured transporter expression"),
    (re.compile(r"\bsafe\s+treatment\s+alternative\b", re.I), "SAFETY_NOT_EVALUATED", "Safety not evaluated"),
    (re.compile(r"\bconfirmed\s+therapeutic\s+superiority\b", re.I), "THERAPEUTIC_SUPERIORITY_OVERCLAIM", "Comparative treatment effect not established"),
    (re.compile(r"\bperfect\s+classifier\b", re.I), "PERFECT_CLASSIFIER_OVERCLAIM", "Perfect separation in the evaluated sample"),
)


def lint_manuscript_claims(text: str) -> dict[str, Any]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for pat, code, alt in FORBIDDEN_CLAIM_PATTERNS:
            if pat.search(line):
                findings.append({
                    "line": lineno,
                    "rule": code,
                    "excerpt": line.strip()[:120],
                    "recommended_alternative": alt,
                })
    return {"ok": len(findings) == 0, "findings": findings}

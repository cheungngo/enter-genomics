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
    (re.compile(r"\bproves?\s+causality\b", re.I), "CAUSAL_OVERCLAIM"),
    (re.compile(r"\bclinical\s+efficacy\s+proven\b", re.I), "CLINICAL_OVERCLAIM"),
    (re.compile(r"\bBAR_INCREMENT\s*=\s*[1-9]\b"), "BAR_INCREMENT_VIOLATION"),
    (re.compile(r"\bmissing\s+values?\s+replaced\s+with\s+0(?:\.0)?\b", re.I), "MISSINGNESS_ZERO_COERCION"),
    (re.compile(r"\bindependent\s+replication\s+across\s+\d+\s+methods?\b", re.I), "METHOD_COUNT_AS_REPLICATION"),
)


def lint_manuscript_claims(text: str) -> dict[str, Any]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for pat, code in FORBIDDEN_CLAIM_PATTERNS:
            if pat.search(line):
                findings.append({"line": lineno, "rule": code, "excerpt": line.strip()[:120]})
    return {"ok": len(findings) == 0, "findings": findings}

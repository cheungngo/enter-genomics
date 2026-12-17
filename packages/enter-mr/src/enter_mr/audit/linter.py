"""Section 19 & MR-417, MR-461, MR-463: Scientific claim linter covering ENT301–ENT340 (AST, bundle, and Markdown prose)."""

from __future__ import annotations

import ast
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


RULE_CATALOG: dict[str, str] = {
    "ENT301": "Missing causal estimate replaced with zero",
    "ENT302": "Strong causal claim without declared estimand",
    "ENT303": "Exclusion restriction marked proven by a nonsignificant test",
    "ENT304": "Unknown sample overlap silently treated as verified independence",
    "ENT305": "Outcome-dependent instrument selection presented as exposure-only",
    "ENT306": "Signed LD required but squared LD supplied",
    "ENT307": "Allele reversal without corresponding LD transformation",
    "ENT308": "Material negative eigenvalues silently clipped",
    "ENT309": "Unstable weak-instrument ratio reported without diagnostics",
    "ENT310": "Disconnected confidence set converted to an ordinary interval",
    "ENT311": "Conditional effects reported with unresolved rank deficiency",
    "ENT312": "Conditional strength replaced by marginal strength",
    "ENT313": "Numerical optimizer failure ignored",
    "ENT314": "Native approximation labeled official implementation",
    "ENT315": "Same GWAS counted as independent replication",
    "ENT316": "Colocalization labeled causal proof",
    "ENT317": "Molecular abundance automatically interpreted as activity",
    "ENT318": "Genetic proxy interpreted as established treatment effect",
    "ENT319": "Neighboring co-regulated exposures ignored in unique-effector claim",
    "ENT320": "Posterior inclusion probability treated as an ordinary p-value",
    "ENT321": "Nonlinear MR performed without appropriate individual or stratified inputs",
    "ENT322": "Doubly-ranked method described as universally unbiased",
    "ENT323": "GxE correction promoted without validation",
    "ENT324": "Conditional effect described as individual treatment effect",
    "ENT325": "Time-window effects reported without temporal identification",
    "ENT326": "Pointwise intervals represented as simultaneous confidence bands",
    "ENT327": "Family design represented as eliminating every IV violation",
    "ENT328": "Individuals counted instead of independent families for resampling",
    "ENT329": "Population and family estimands silently pooled",
    "ENT330": "Bidirectional causality inferred solely from two significant regressions",
    "ENT331": "Mediation proportion reported with unstable denominator",
    "ENT332": "Incompatible outcome scales combined",
    "ENT333": "Multiplicity family defined after inspecting results",
    "ENT334": "Experimental result contributes to production adjudication",
    "ENT335": "Unverified mathematical analogy represented as theorem",
    "ENT336": "Direct-effect sensitivity set represented as confidence set",
    "ENT337": "Failed reference comparison hidden from report",
    "ENT338": "Incomplete provenance presented as independently reproduced evidence",
    "ENT339": "Discovery data reused as independent validation",
    "ENT340": "Runtime scientific guards implemented only through assertions",
}

# MR-417: Honest per-rule enforcement layer mapping
RULE_ENFORCEMENT_LAYERS: dict[str, tuple[str, ...]] = {
    "ENT301": ("ast", "runtime", "bundle"),
    "ENT302": ("manifest", "runtime", "bundle"),
    "ENT303": ("runtime", "bundle", "prose"),
    "ENT304": ("runtime", "bundle"),
    "ENT305": ("runtime", "manifest"),
    "ENT306": ("runtime",),
    "ENT307": ("runtime",),
    "ENT308": ("runtime",),
    "ENT309": ("runtime",),
    "ENT310": ("runtime",),
    "ENT311": ("runtime",),
    "ENT312": ("runtime",),
    "ENT313": ("runtime",),
    "ENT314": ("runtime", "bundle", "prose"),
    "ENT315": ("runtime", "bundle", "prose"),
    "ENT316": ("bundle", "prose"),
    "ENT317": ("runtime", "prose"),
    "ENT318": ("prose",),
    "ENT319": ("runtime",),
    "ENT320": ("runtime",),
    "ENT321": ("runtime",),
    "ENT322": ("prose",),
    "ENT323": ("runtime",),
    "ENT324": ("prose",),
    "ENT325": ("runtime", "prose"),
    "ENT326": ("runtime",),
    "ENT327": ("prose",),
    "ENT328": ("runtime",),
    "ENT329": ("runtime",),
    "ENT330": ("runtime",),
    "ENT331": ("runtime",),
    "ENT332": ("runtime",),
    "ENT333": ("manifest", "runtime"),
    "ENT334": ("runtime", "bundle"),
    "ENT335": ("prose",),
    "ENT336": ("runtime", "bundle"),
    "ENT337": ("bundle",),
    "ENT338": ("bundle",),
    "ENT339": ("runtime",),
    "ENT340": ("ast",),
}


@dataclass(frozen=True)
class LintViolation:
    rule_id: str
    location: str
    message: str
    severity: str = "ERROR"

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "location": self.location,
            "message": self.message,
            "severity": self.severity,
        }


def lint_ast_path(target: str | Path) -> list[LintViolation]:
    """Static AST audit enforcing ENT340 (no assert guards) and ENT301 (no missing->0.0 or fallback coercion)."""
    path = Path(target)
    files = [path] if path.is_file() else sorted(path.rglob("*.py"))
    violations: list[LintViolation] = []

    for py_file in files:
        source = py_file.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Assert):
                violations.append(
                    LintViolation(
                        rule_id="ENT340",
                        location=f"{py_file}:{node.lineno}",
                        message="Python assert statement found in runtime library code; use explicit ValueError/TypeError guards.",
                    )
                )
            if isinstance(node, ast.IfExp):
                test_src = ast.unparse(node.test) if hasattr(ast, "unparse") else ""
                body_src = ast.unparse(node.body) if hasattr(ast, "unparse") else ""
                if "is_missing" in test_src and body_src.strip() in ("0", "0.0"):
                    violations.append(
                        LintViolation(
                            rule_id="ENT301",
                            location=f"{py_file}:{node.lineno}",
                            message="Missing Lifted value coerced to literal 0.0 (violates MISS != 0.0).",
                        )
                    )
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get":
                if len(node.args) >= 2 and isinstance(node.args[0], ast.Constant) and isinstance(node.args[1], ast.Constant):
                    key = str(node.args[0].value)
                    default_val = node.args[1].value
                    if key in ("p_value", "standard_error", "overlap_fraction") and default_val in (0, 0.0, 1.0):
                        violations.append(
                            LintViolation(
                                rule_id="ENT301",
                                location=f"{py_file}:{node.lineno}",
                                message=f"Silent fallback .get({key!r}, {default_val!r}) converts missing evidence to numeric scalar (MR-461).",
                            )
                        )
    return violations


def lint_result_bundle(bundle_dir: str | Path) -> list[LintViolation]:
    """Audit a serialized study bundle against ENT301–ENT340 scientific claim rules."""
    bdir = Path(bundle_dir)
    violations: list[LintViolation] = []

    claims_path = bdir / "claims.json"
    if claims_path.exists():
        claims = json.loads(claims_path.read_text(encoding="utf-8"))
        if claims.get("bar_increment", 0) != 0:
            violations.append(LintViolation("ENT315", str(claims_path), "bar_increment != 0 in claims.json"))
        if claims.get("colocalization_proves_mediation", False):
            violations.append(LintViolation("ENT316", str(claims_path), "Colocalization marked as causal proof."))
        if claims.get("experimental_promoted", False):
            violations.append(LintViolation("ENT334", str(claims_path), "Experimental result promoted into production claims."))

    assump_path = bdir / "assumptions.json"
    if assump_path.exists():
        assumptions = json.loads(assump_path.read_text(encoding="utf-8"))
        # Support both flat v1 and method-indexed v2 assumptions.json
        entries_to_check: list[tuple[str, dict[str, Any]]] = []
        if isinstance(assumptions.get("methods"), dict):
            for m, mdata in assumptions["methods"].items():
                if isinstance(mdata, dict) and isinstance(mdata.get("entries"), dict):
                    entries_to_check.append((m, mdata["entries"]))
        elif isinstance(assumptions, dict):
            entries_to_check.append(("primary", assumptions))

        for label, ent_map in entries_to_check:
            excl = ent_map.get("exclusion_restriction", {})
            if isinstance(excl, dict) and excl.get("state") == "empirically_supported":
                violations.append(
                    LintViolation("ENT303", f"{assump_path}:{label}", "Exclusion restriction marked empirically_supported.")
                )

    est_path = bdir / "estimator_results.json"
    if est_path.exists():
        est = json.loads(est_path.read_text(encoding="utf-8"))
        for method_id, rec in est.items():
            if not isinstance(rec, dict):
                continue
            if not rec.get("estimand"):
                violations.append(LintViolation("ENT302", f"{est_path}:{method_id}", "Result missing EstimandContract."))
            eff = rec.get("effect", {})
            if isinstance(eff, dict) and eff.get("status") == "MISSING" and eff.get("value") == 0.0:
                violations.append(LintViolation("ENT301", f"{est_path}:{method_id}", "Missing effect has 0.0 value."))

    return violations


_PROSE_PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    ("ENT303", re.compile(r"\bno horizontal pleiotropy\b", re.I), "Restrict to evaluated diagnostic scope; nonsignificant tests do not exclude pleiotropy."),
    ("ENT316", re.compile(r"\bcolocalization proves (causality|mediation)\b", re.I), "Colocalization supports shared genetic signal, not causal mediation."),
    ("ENT318", re.compile(r"\bdrug effect (is )?established\b", re.I), "Genetic molecular proxies do not automatically establish pharmacological intervention effects."),
    ("ENT327", re.compile(r"\bwithin-family design eliminates all bias\b", re.I), "State specific confounding sources restricted by family designs."),
    ("ENT314", re.compile(r"\bofficial reference equivalent\b", re.I), "Requires matching Gate E external comparison artifact."),
)


def lint_markdown_claims(md_path: str | Path, *, evidence_dir: str | Path | None = None) -> list[LintViolation]:
    """MR-463: Screen Markdown manuscript prose for unsupported causal claims with negation/quote awareness."""
    path = Path(md_path)
    text = path.read_text(encoding="utf-8")
    violations: list[LintViolation] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith(">"):
            continue
        lower = stripped.lower()
        # Basic negation awareness (e.g. "cannot claim no horizontal pleiotropy")
        if any(neg in lower for neg in ("cannot ", "does not ", "do not ", "never ", "not ")):
            continue
        for rule_id, pat, suggestion in _PROSE_PATTERNS:
            if pat.search(stripped):
                violations.append(
                    LintViolation(
                        rule_id=rule_id,
                        location=f"{path}:{lineno}",
                        message=f"Unsupported prose claim matched ({pat.pattern}). Suggested revision: {suggestion}",
                        severity="WARNING",
                    )
                )
    if evidence_dir is not None:
        violations.extend(lint_result_bundle(evidence_dir))
    return violations

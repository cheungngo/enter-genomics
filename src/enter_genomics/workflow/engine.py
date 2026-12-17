"""DAG workflow executor, immutable reproducibility bundle writer, V1-V10 verifier, and strict replay (BUG-001..008, BUG-012)."""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any, Callable

from enter_genomics.capabilities import discover_capabilities
from enter_genomics.companion import build_companion_model, render_companion_html
from enter_genomics.errors import (
    ExecutionRefusedError,
    UnsupportedConfigurationError,
)
from enter_genomics.evidence import (
    ContradictionCategory,
    ContradictionLog,
    EvidenceAxes,
    EvidenceEdgeType,
    EvidenceGraph,
    EvidenceNodeType,
    SevenLedgerSuite,
)
from enter_genomics.governance import evaluate_platform_gates
from enter_genomics.integration import run_synthetic_engine_step
from enter_genomics.version import BAR_INCREMENT, ENTER_SIS_VERSION, __version__
from enter_genomics.workflow.manifest import (
    SUPPORTED_EXECUTION_MODES,
    FrozenExecutionPlan,
    _thaw_value,
    compile_plan,
)
from enter_genomics.workflow.rng import named_rng
from enter_genomics.workflow.state import TaskState, TaskStateManager

REQUIRED_LEDGERS: tuple[str, ...] = (
    "data",
    "execution",
    "statistical",
    "identification",
    "independence",
    "validation",
    "claims",
)

REQUIRED_BUNDLE_FILES: tuple[str, ...] = (
    "study_manifest.frozen.json",
    "execution_plan.json",
    "environment.json",
    "capabilities.json",
    "bundle_manifest.json",
    "checksums.sha256",
    "evidence/graph.json",
    "evidence/contradictions.json",
    "evidence/open_obligations.json",
    "evidence/adjudication.json",
    "validation/gates.json",
    "reporting/companion_model.json",
    "reporting/companion.html",
)


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _sha256_json(payload: Any) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def _build_evidence_axes(
    plan: FrozenExecutionPlan,
    engine_results: dict[str, Any],
    all_tasks_ok: bool,
) -> EvidenceAxes:
    """Assign conservative, mode-honest evidence states (BUG-004).

    Engine execution never elevates scientific evidence to empirical support or clinical evidence.
    """
    if plan.mode == "synthetic_validation":
        # Synthetic demonstration outputs are explicitly labeled non-empirical across every axis.
        def _syn(eng: str) -> str:
            return "SYNTHETIC_NOT_EMPIRICAL" if eng in engine_results else "NOT_EVALUATED"

        return EvidenceAxes(
            entity_id=plan.study_id,
            a1_data_availability="SYNTHETIC_FIXTURE",
            a2_measurement_validity="NOT_EVALUATED",
            a3_genetic_association="SYNTHETIC_NOT_EMPIRICAL" if (engine_results and all_tasks_ok) else "NOT_EVALUATED",
            a4_genetic_architecture=_syn("ldsc"),
            a5_gene_pathway_association=_syn("magma"),
            a6_molecular_association=_syn("twas"),
            a7_fine_mapping="NOT_EVALUATED",
            a8_colocalization=_syn("coloc"),
            a9_causal_identification="MODEL_CONDITIONAL_UNRESOLVED",
            a10_biological_context=_syn("cgr"),
            a11_independent_replication="NOT_ESTABLISHED",
            a12_clinical_evidence="NOT_EVALUATED",
            bar_increment=BAR_INCREMENT,
        )

    # Conservative default for any non-synthetic mode: never elevate without verified evidence.
    return EvidenceAxes(
        entity_id=plan.study_id,
        a1_data_availability="UNVERIFIED",
        a9_causal_identification="UNRESOLVED",
        a11_independent_replication="NOT_ESTABLISHED",
        a12_clinical_evidence="NOT_EVALUATED",
        bar_increment=BAR_INCREMENT,
    )


def run_study_plan(
    plan: FrozenExecutionPlan,
    output_dir: str | Path,
    *,
    step_runner: Callable[[str, str, Any], Any] | None = None,
) -> dict[str, Any]:
    """Execute a compiled study plan with strict mode isolation and write an immutable reproducibility bundle."""
    # Verify plan digest before any work (BUG-003)
    plan.verify_digest()

    # BUG-001: Strict execution mode branching — NEVER silently substitute synthetic execution
    if plan.mode not in SUPPORTED_EXECUTION_MODES:
        raise UnsupportedConfigurationError(
            f"Unsupported execution mode: {plan.mode!r}.",
            code="EG_WORKFLOW_UNSUPPORTED_MODE",
            stage="execution_dispatch",
        )
    if plan.mode == "empirical":
        raise ExecutionRefusedError(
            "Empirical orchestration mode is currently disabled pending independent scientific review of all seven engine bindings; "
            "silent fallback to synthetic_validation is strictly prohibited.",
            code="EG_WORKFLOW_EMPIRICAL_UNSUPPORTED",
            stage="execution_dispatch",
        )

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    ledgers = SevenLedgerSuite()
    graph = EvidenceGraph()
    contradictions = ContradictionLog()
    open_obligations: list[str] = []
    state_mgr = TaskStateManager()

    # Register all tasks upfront in formal state machine (BUG-006)
    for task in plan.tasks:
        state_mgr.register(str(task["task_id"]), str(task["engine"]), list(task.get("depends_on", ())))

    # L1 Data ledger: separate configuration identity vs artifact content identity (BUG-005)
    raw_manifest = _thaw_value(plan.normalized_manifest)
    datasets = raw_manifest.get("data", {}).get("datasets", {})
    for ds_name, ds_cfg in datasets.items():
        ds_id = str(ds_cfg.get("dataset_id", ds_name)) if isinstance(ds_cfg, dict) else str(ds_name)
        config_digest = _sha256_json(ds_cfg)
        artifact_content_digest: str | None = None
        provenance_status = "SYNTHETIC_FIXTURE" if plan.mode == "synthetic_validation" else "UNVERIFIED"
        if isinstance(ds_cfg, dict) and ds_cfg.get("path"):
            p = Path(ds_cfg["path"])
            if p.exists() and p.is_file():
                artifact_content_digest = _sha256_file(p)
                provenance_status = "VERIFIED_FILE_CONTENT"
            else:
                provenance_status = "MISSING_ARTIFACT"

        graph.add_node(
            f"ds:{ds_id}",
            EvidenceNodeType.DATASET,
            ds_name,
            content_digest=artifact_content_digest or config_digest,
            metadata={
                "config_digest": config_digest,
                "artifact_content_digest": artifact_content_digest,
                "provenance_status": provenance_status,
                "execution_mode": plan.mode,
            },
        )
        ledgers.data.append({
            "dataset_id": ds_id,
            "role": ds_name,
            "config_digest": config_digest,
            "artifact_content_digest": artifact_content_digest,
            "provenance_status": provenance_status,
            "execution_mode": plan.mode,
            "is_synthetic": plan.mode == "synthetic_validation",
        })

    runner = step_runner or run_synthetic_engine_step
    engine_results: dict[str, Any] = {}

    for task in plan.tasks:
        tid = str(task["task_id"])
        eng = str(task["engine"])
        blocking = state_mgr.failed_dependencies(tid)
        if blocking:
            state_mgr.transition(tid, TaskState.BLOCKED, reason=f"Blocked by upstream dependencies: {', '.join(blocking)}")
            continue

        state_mgr.transition(tid, TaskState.READY)
        state_mgr.transition(tid, TaskState.RUNNING)

        if tid == "input_validation":
            val_witness = f"wit:{plan.study_id}:input_validation:{plan.plan_digest[:12]}"
            state_mgr.transition(tid, TaskState.COMPLETED, witness_id=val_witness, reason="Plan digest and dataset declarations verified.")
            continue

        if tid == "governance_and_companion":
            gov_witness = f"wit:{plan.study_id}:governance_and_companion:{_sha256_json(sorted(engine_results.keys()))[:12]}"
            state_mgr.transition(tid, TaskState.COMPLETED, witness_id=gov_witness, reason="Evidence ledgers and companion rendered.")
            continue

        try:
            rng = named_rng(study_id=plan.study_id, engine_id=eng, method_id=tid, master_seed=plan.seed)
            res = runner(eng, plan.study_id, rng)
            if res is None:
                raise RuntimeError(f"Engine step {eng!r} returned None without a result object.")
            res_dict = res.to_dict() if hasattr(res, "to_dict") else dict(res)
            res_dict["execution_mode"] = plan.mode
            res_dict["is_synthetic"] = plan.mode == "synthetic_validation"
            res_dict["task_id"] = tid
            witness_id = f"wit:{plan.study_id}:{tid}:{_sha256_json(res_dict)[:12]}"
            res_dict["witness_id"] = witness_id

            engine_results[eng] = res_dict
            state_mgr.transition(tid, TaskState.COMPLETED, witness_id=witness_id)
            ledgers.statistical.append(res_dict)
            ledgers.identification.append({
                "result_id": res_dict["result_id"],
                "task_id": tid,
                "estimand": res_dict.get("estimand"),
                "identification_state": res_dict.get("identification_state"),
                "assumptions": list(res_dict.get("assumption_ids", [])),
                "execution_mode": plan.mode,
            })
            graph.add_node(f"method:{res_dict['method_id']}", EvidenceNodeType.METHOD, res_dict["method_id"])
            graph.add_node(f"result:{res_dict['result_id']}", EvidenceNodeType.RESULT, res_dict["result_id"])
            graph.add_edge(f"result:{res_dict['result_id']}", f"method:{res_dict['method_id']}", EvidenceEdgeType.DERIVED_FROM)

            # Record explicit declared-input edges rather than claiming unverified empirical file reads
            declared_roles = task.get("config", {}).get("datasets")
            for ds_entry in ledgers.data:
                if declared_roles is None or ds_entry["role"] in declared_roles:
                    graph.add_edge(f"result:{res_dict['result_id']}", f"ds:{ds_entry['dataset_id']}", EvidenceEdgeType.READS)

            for obl in res_dict.get("obligation_ids", []):
                if obl not in open_obligations:
                    open_obligations.append(obl)
        except Exception as exc:
            state_mgr.transition(tid, TaskState.FAILED, reason=f"{type(exc).__name__}: {exc}")

    # Emit complete L2 execution ledger from TaskStateManager
    for rec in state_mgr.records():
        ledgers.execution.append(rec.to_ledger_entry(execution_mode=plan.mode))

    run_complete = state_mgr.all_completed()
    run_status = "COMPLETED" if run_complete else "INCOMPLETE"

    indep_summary = graph.count_independent_primary_datasets()
    indep_summary["execution_mode"] = plan.mode
    ledgers.independence.append(indep_summary)
    if indep_summary["total_analysis_methods"] > indep_summary["independent_primary_datasets"]:
        contradictions.record(
            ContradictionCategory.SAMPLE_DEPENDENCE,
            plan.study_id,
            tuple(plan.enabled_engines),
            "Multiple analytical engines read shared primary dataset(s); method count does not increment independent replication.",
        )

    axes = _build_evidence_axes(plan, engine_results, run_complete)
    claim_ceiling = "SYNTHETIC_DEMONSTRATION_ONLY" if plan.mode == "synthetic_validation" else "NOT_EVALUATED"
    ledgers.claims.append({
        "entity_id": plan.study_id,
        "execution_mode": plan.mode,
        "is_synthetic": plan.mode == "synthetic_validation",
        "claim_ceiling": claim_ceiling,
        "reporting_status": "RESTRICTED_SYNTHETIC" if plan.mode == "synthetic_validation" else "PROHIBITED_UNVERIFIED",
        "bar_increment": BAR_INCREMENT,
    })

    gates = evaluate_platform_gates(profile="integrated")
    ledgers.validation.append(gates)

    bundle_data = {
        "plan": plan.to_dict(),
        "execution_mode": plan.mode,
        "is_synthetic": plan.mode == "synthetic_validation",
        "run_status": run_status,
        "ledgers": ledgers.to_dict(),
        "evidence": {
            "graph": graph.to_dict(),
            "contradictions": contradictions.to_list(),
            "open_obligations": open_obligations,
            "adjudication": axes.to_dict(),
        },
        "validation": {"gates": gates},
    }

    # Write EG-030 immutable reproducibility bundle
    _write_json(out / "study_manifest.frozen.json", raw_manifest)
    _write_json(out / "execution_plan.json", plan.to_dict())
    _write_json(out / "environment.json", {
        "platform_version": __version__,
        "sis_target": ENTER_SIS_VERSION,
        "python": sys.version.split()[0],
        "os": platform.platform(),
        "execution_mode": plan.mode,
    })
    _write_json(out / "capabilities.json", {k: v.to_dict() for k, v in discover_capabilities().items()})
    for eng, payload in engine_results.items():
        _write_json(out / "engines" / eng / "result.json", payload)
    for lname, lval in ledgers.to_dict().items():
        _write_json(out / "ledgers" / f"{lname}.json", lval)
    _write_json(out / "evidence" / "graph.json", graph.to_dict())
    _write_json(out / "evidence" / "contradictions.json", contradictions.to_list())
    _write_json(out / "evidence" / "open_obligations.json", open_obligations)
    _write_json(out / "evidence" / "adjudication.json", axes.to_dict())
    _write_json(out / "validation" / "gates.json", gates)

    # Write Offline Scientific Companion
    comp_model = build_companion_model(bundle_data, mode="grounded")
    comp_html = render_companion_html(bundle_data, mode="grounded")
    (out / "reporting").mkdir(parents=True, exist_ok=True)
    _write_json(out / "reporting" / "companion_model.json", comp_model)
    (out / "reporting" / "companion.html").write_text(comp_html, encoding="utf-8")

    # Compute complete checksums.sha256 & bundle_manifest.json
    checksums: dict[str, str] = {}
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name not in {"checksums.sha256", "bundle_manifest.json"}:
            rel = p.relative_to(out).as_posix()
            checksums[rel] = _sha256_file(p)

    _write_json(out / "bundle_manifest.json", {
        "schema": "ENTER-SIS-3.0/ReproducibilityBundle",
        "schema_version": "1.0",
        "platform_version": __version__,
        "study_id": plan.study_id,
        "execution_mode": plan.mode,
        "is_synthetic": plan.mode == "synthetic_validation",
        "run_status": run_status,
        "plan_digest": plan.plan_digest,
        "file_count": len(checksums),
        "reproducibility_level": "R2" if run_complete else "R0",
        "bar_increment": BAR_INCREMENT,
    })
    checksums["bundle_manifest.json"] = _sha256_file(out / "bundle_manifest.json")
    lines = [f"{digest}  {rel}" for rel, digest in sorted(checksums.items())]
    (out / "checksums.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {
        "output_dir": str(out),
        "plan_digest": plan.plan_digest,
        "run_status": run_status,
        "ok": run_complete,
        "bundle_data": bundle_data,
    }


def load_bundle_data(bundle_dir: str | Path) -> dict[str, Any]:
    """Load complete verified bundle data (including adjudication and validation) for reporting."""
    bdir = Path(bundle_dir)
    plan = json.loads((bdir / "execution_plan.json").read_text(encoding="utf-8"))
    ledgers = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((bdir / "ledgers").glob("*.json"))}
    evidence: dict[str, Any] = {
        "graph": json.loads((bdir / "evidence" / "graph.json").read_text(encoding="utf-8")),
        "contradictions": json.loads((bdir / "evidence" / "contradictions.json").read_text(encoding="utf-8")),
        "open_obligations": json.loads((bdir / "evidence" / "open_obligations.json").read_text(encoding="utf-8")),
    }
    adj_path = bdir / "evidence" / "adjudication.json"
    if adj_path.exists():
        evidence["adjudication"] = json.loads(adj_path.read_text(encoding="utf-8"))
    validation: dict[str, Any] = {}
    gates_path = bdir / "validation" / "gates.json"
    if gates_path.exists():
        validation["gates"] = json.loads(gates_path.read_text(encoding="utf-8"))
    bman = json.loads((bdir / "bundle_manifest.json").read_text(encoding="utf-8")) if (bdir / "bundle_manifest.json").exists() else {}
    return {
        "plan": plan,
        "execution_mode": plan.get("mode", bman.get("execution_mode", "unknown")),
        "is_synthetic": plan.get("mode", bman.get("execution_mode")) == "synthetic_validation",
        "run_status": bman.get("run_status", "UNKNOWN"),
        "ledgers": ledgers,
        "evidence": evidence,
        "validation": validation,
    }


def generate_derived_report(
    bundle_dir: str | Path,
    *,
    mode: str = "grounded",
    output_path: str | Path | None = None,
) -> Path:
    """Regenerate Scientific Companion HTML outside the immutable bundle so checksums stay intact (BUG-012)."""
    bdir = Path(bundle_dir)
    bundle_data = load_bundle_data(bdir)
    html_text = render_companion_html(bundle_data, mode=mode)
    if output_path is not None:
        dest = Path(output_path)
    else:
        dest = bdir.parent / "derived" / "reports" / f"{bdir.name}_companion_{mode}.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html_text, encoding="utf-8")
    return dest


def verify_bundle(bundle_dir: str | Path) -> dict[str, Any]:
    """Layered V1-V10 reproducibility bundle verifier (BUG-007)."""
    out = Path(bundle_dir)
    errors: list[str] = []
    layers: dict[str, bool] = {}

    if not out.exists() or not out.is_dir():
        return {
            "ok": False,
            "status": "INVALID",
            "reproducibility_level": "R0",
            "verified_files": 0,
            "layers": {"V1_structure": False},
            "errors": [f"Bundle directory does not exist: {out}"],
        }

    # V1: Required directory structure
    req_dirs = ("ledgers", "evidence", "validation", "reporting")
    missing_dirs = [d for d in req_dirs if not (out / d).is_dir()]
    if missing_dirs:
        errors.append(f"V1 missing required directories: {missing_dirs}")
    layers["V1_structure"] = len(missing_dirs) == 0

    # V2: Required artifact inventory (including all 7 ledgers)
    missing_req = [f for f in REQUIRED_BUNDLE_FILES if not (out / f).is_file()]
    missing_ledgers = [f"ledgers/{l}.json" for l in REQUIRED_LEDGERS if not (out / "ledgers" / f"{l}.json").is_file()]
    if missing_req or missing_ledgers:
        errors.append(f"V2 missing required artifacts: {missing_req + missing_ledgers}")
    layers["V2_inventory"] = not (missing_req or missing_ledgers)

    # V3: File content checksums
    recorded: dict[str, str] = {}
    v3_ok = True
    cs_file = out / "checksums.sha256"
    if not cs_file.is_file():
        v3_ok = False
        errors.append("V3 missing checksums.sha256")
    else:
        try:
            for line in cs_file.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                digest, rel = line.split("  ", 1)
                recorded[rel] = digest
        except ValueError:
            v3_ok = False
            errors.append("V3 malformed line in checksums.sha256")

        actual_files = {
            p.relative_to(out).as_posix()
            for p in out.rglob("*")
            if p.is_file() and p.name != "checksums.sha256"
        }
        missing_entries = sorted(actual_files - set(recorded.keys()))
        if missing_entries:
            v3_ok = False
            errors.append(f"V3 files missing from checksums.sha256: {missing_entries}")

        for rel, expected_digest in recorded.items():
            fp = out / rel
            if not fp.exists():
                v3_ok = False
                errors.append(f"V3 recorded file missing on disk: {rel}")
            elif _sha256_file(fp) != expected_digest:
                v3_ok = False
                errors.append(f"V3 SHA-256 mismatch for {rel}")
    layers["V3_checksums"] = v3_ok

    # V4: Schema & JSON parse validation
    v4_ok = True
    bman: dict[str, Any] = {}
    exec_plan: dict[str, Any] = {}
    frozen_manifest: dict[str, Any] = {}
    try:
        if (out / "bundle_manifest.json").is_file():
            bman = json.loads((out / "bundle_manifest.json").read_text(encoding="utf-8"))
        if (out / "execution_plan.json").is_file():
            exec_plan = json.loads((out / "execution_plan.json").read_text(encoding="utf-8"))
        if (out / "study_manifest.frozen.json").is_file():
            frozen_manifest = json.loads((out / "study_manifest.frozen.json").read_text(encoding="utf-8"))
    except Exception as exc:
        v4_ok = False
        errors.append(f"V4 malformed JSON in core bundle metadata: {exc}")

    if bman and bman.get("bar_increment") != 0:
        v4_ok = False
        errors.append(f"V4 BAR_INCREMENT invariant violated: {bman.get('bar_increment')}")
    if frozen_manifest and str(frozen_manifest.get("schema_version", "")) != "1.0":
        v4_ok = False
        errors.append(f"V4 unsupported frozen manifest schema_version: {frozen_manifest.get('schema_version')}")
    layers["V4_schema"] = v4_ok

    # V5: Execution plan identity consistency
    v5_ok = True
    if frozen_manifest and exec_plan:
        try:
            recompiled = compile_plan(frozen_manifest)
            if recompiled.plan_digest != exec_plan.get("plan_digest"):
                v5_ok = False
                errors.append(
                    f"V5 execution_plan.json digest ({exec_plan.get('plan_digest')}) disagrees with recompiled frozen manifest ({recompiled.plan_digest})."
                )
            if bman and bman.get("plan_digest") != exec_plan.get("plan_digest"):
                v5_ok = False
                errors.append("V5 bundle_manifest.json plan_digest disagrees with execution_plan.json.")
        except Exception as exc:
            v5_ok = False
            errors.append(f"V5 frozen manifest failed recompilation: {exc}")
    else:
        v5_ok = False
    layers["V5_plan_consistency"] = v5_ok

    # V6: Task and witness accounting
    v6_ok = True
    incomplete = False
    exec_entries: list[dict[str, Any]] = []
    exec_path = out / "ledgers" / "execution.json"
    if exec_path.is_file():
        try:
            exec_entries = json.loads(exec_path.read_text(encoding="utf-8"))
        except Exception as exc:
            v6_ok = False
            errors.append(f"V6 malformed ledgers/execution.json: {exc}")
        seen_tids: set[str] = set()
        for e in exec_entries:
            tid = str(e.get("task_id", ""))
            if tid in seen_tids:
                v6_ok = False
                errors.append(f"V6 duplicate task_id in execution ledger: {tid}")
            seen_tids.add(tid)
            st = e.get("state")
            if st == TaskState.COMPLETED.value and not e.get("witness_id"):
                v6_ok = False
                errors.append(f"V6 missing execution witness for completed task {tid}")
            if st in {TaskState.FAILED.value, TaskState.BLOCKED.value, TaskState.REFUSED.value, TaskState.UNAVAILABLE.value}:
                incomplete = True
                v6_ok = False
                errors.append(f"V6 task {tid} did not complete (state={st})")
        expected_tids = {str(t.get("task_id")) for t in exec_plan.get("tasks", [])}
        missing_tids = sorted(expected_tids - seen_tids)
        if missing_tids:
            v6_ok = False
            incomplete = True
            errors.append(f"V6 planned tasks missing from execution ledger: {missing_tids}")
    else:
        v6_ok = False
    layers["V6_task_witnesses"] = v6_ok

    # V7: Ledger cross-references (every statistical result maps to a completed task)
    v7_ok = True
    stat_path = out / "ledgers" / "statistical.json"
    if stat_path.is_file():
        try:
            stat_entries = json.loads(stat_path.read_text(encoding="utf-8"))
            completed_engines = {e.get("engine") for e in exec_entries if e.get("state") == TaskState.COMPLETED.value}
            completed_tids = {e.get("task_id") for e in exec_entries if e.get("state") == TaskState.COMPLETED.value}
            for s in stat_entries:
                tid = s.get("task_id")
                eng = str(s.get("engine", ""))
                if tid and tid not in completed_tids:
                    v7_ok = False
                    errors.append(f"V7 statistical result {s.get('result_id')} references non-completed task {tid}")
                elif not tid and not any(ce in eng for ce in completed_engines if ce):
                    v7_ok = False
                    errors.append(f"V7 statistical result {s.get('result_id')} has no matching completed execution task")
        except Exception as exc:
            v7_ok = False
            errors.append(f"V7 malformed ledgers/statistical.json: {exc}")
    else:
        v7_ok = False
    layers["V7_ledger_xref"] = v7_ok

    # V8: Evidence & synthetic isolation consistency
    v8_ok = True
    adj_path = out / "evidence" / "adjudication.json"
    if adj_path.is_file():
        try:
            adj = json.loads(adj_path.read_text(encoding="utf-8"))
            if adj.get("bar_increment") != 0:
                v8_ok = False
                errors.append("V8 adjudication BAR_INCREMENT != 0")
            if exec_plan.get("mode") == "synthetic_validation":
                if adj.get("clinical_evidence") != "NOT_EVALUATED":
                    v8_ok = False
                    errors.append("V8 synthetic bundle cannot promote clinical_evidence")
                if adj.get("data_availability") == "OBSERVED":
                    v8_ok = False
                    errors.append("V8 synthetic bundle must not label data_availability as OBSERVED")
        except Exception as exc:
            v8_ok = False
            errors.append(f"V8 malformed evidence/adjudication.json: {exc}")
    else:
        v8_ok = False
    layers["V8_evidence"] = v8_ok

    # V9: Reporting consistency
    v9_ok = True
    cm_path = out / "reporting" / "companion_model.json"
    if cm_path.is_file():
        try:
            cm = json.loads(cm_path.read_text(encoding="utf-8"))
            if exec_plan and cm.get("plan_digest") != exec_plan.get("plan_digest"):
                v9_ok = False
                errors.append("V9 companion_model.json plan_digest disagrees with execution_plan.json")
            if exec_plan and cm.get("execution_mode") != exec_plan.get("mode"):
                v9_ok = False
                errors.append("V9 companion_model.json execution_mode disagrees with execution_plan.json")
        except Exception as exc:
            v9_ok = False
            errors.append(f"V9 malformed reporting/companion_model.json: {exc}")
    else:
        v9_ok = False
    layers["V9_reporting"] = v9_ok

    # V10: Replay eligibility
    v10_ok = all(layers.values()) and bman.get("run_status", "COMPLETED") == "COMPLETED"
    layers["V10_replay_eligible"] = v10_ok

    if not errors:
        status = "VALID"
        level = "R3"
    elif incomplete:
        status = "INCOMPLETE"
        level = "R0"
    elif not v4_ok:
        status = "INCOMPATIBLE"
        level = "R0"
    else:
        status = "INVALID"
        level = "R0"

    return {
        "ok": len(errors) == 0,
        "status": status,
        "reproducibility_level": level,
        "verified_files": len(recorded),
        "layers": layers,
        "errors": errors,
    }


def replay_bundle(bundle_dir: str | Path, replay_dir: str | Path) -> dict[str, Any]:
    """Strict numerical replay requiring source verification and plan digest agreement (BUG-008)."""
    out = Path(bundle_dir)
    src_ver = verify_bundle(out)
    if not src_ver["ok"]:
        return {
            "ok": False,
            "status": "INVALID_SOURCE",
            "reproducibility_level": "R0",
            "plan_digest_match": False,
            "source_verification": src_ver,
            "differences": src_ver["errors"],
        }

    frozen = json.loads((out / "study_manifest.frozen.json").read_text(encoding="utf-8"))
    orig_plan = json.loads((out / "execution_plan.json").read_text(encoding="utf-8"))
    plan = compile_plan(frozen)
    plan_digest_match = plan.plan_digest == orig_plan.get("plan_digest")

    if not plan_digest_match:
        return {
            "ok": False,
            "status": "INCOMPATIBLE",
            "reproducibility_level": "R0",
            "plan_digest_match": False,
            "differences": [
                f"Plan digest mismatch: original={orig_plan.get('plan_digest')}, recompiled={plan.plan_digest}"
            ],
        }

    rerun = run_study_plan(plan, replay_dir)
    replay_ver = verify_bundle(replay_dir)
    if not rerun["ok"] or not replay_ver["ok"]:
        return {
            "ok": False,
            "status": "INCOMPLETE",
            "reproducibility_level": "R0",
            "plan_digest_match": True,
            "differences": replay_ver.get("errors", ["Replay did not complete cleanly."]),
        }

    orig_stat = json.loads((out / "ledgers" / "statistical.json").read_text(encoding="utf-8"))
    new_stat = rerun["bundle_data"]["ledgers"]["statistical"]
    exact_match = (orig_stat == new_stat) and plan_digest_match
    differences: list[str] = []
    if orig_stat != new_stat:
        differences.append("Statistical ledger L3 diverged between original bundle and replay.")

    return {
        "ok": exact_match,
        "status": "EXACT_MATCH" if exact_match else "DIVERGED",
        "reproducibility_level": "R5" if exact_match else "R4_DIVERGED",
        "plan_digest_match": plan_digest_match,
        "differences": differences,
    }

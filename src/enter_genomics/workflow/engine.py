"""DAG workflow executor, reproducibility bundle writer, and verifier (EG-018 / EG-030)."""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from enum import Enum
from pathlib import Path
from typing import Any

from enter_genomics.capabilities import discover_capabilities
from enter_genomics.companion import build_companion_model, render_companion_html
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
from enter_genomics.workflow.manifest import FrozenExecutionPlan, compile_plan
from enter_genomics.workflow.rng import named_rng


class TaskState(str, Enum):
    REGISTERED = "registered"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    REFUSED = "refused"
    BLOCKED = "blocked"
    FAILED = "failed"
    UNAVAILABLE = "unavailable"
    SKIPPED = "skipped"
    CACHED_VERIFIED = "cached_verified"


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_study_plan(plan: FrozenExecutionPlan, output_dir: str | Path) -> dict[str, Any]:
    """Execute a compiled study plan and write the full EG-030 reproducibility bundle."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    ledgers = SevenLedgerSuite()
    graph = EvidenceGraph()
    contradictions = ContradictionLog()
    open_obligations: list[str] = []

    # L1 Data ledger & dataset nodes
    datasets = plan.normalized_manifest.get("data", {}).get("datasets", {})
    for ds_name, ds_cfg in datasets.items():
        ds_id = str(ds_cfg.get("dataset_id", ds_name)) if isinstance(ds_cfg, dict) else str(ds_name)
        ds_digest = hashlib.sha256(json.dumps(ds_cfg, sort_keys=True).encode("utf-8")).hexdigest()
        graph.add_node(f"ds:{ds_id}", EvidenceNodeType.DATASET, ds_name, content_digest=ds_digest)
        ledgers.data.append({"dataset_id": ds_id, "role": ds_name, "content_digest": ds_digest})

    engine_results: dict[str, Any] = {}
    for task in plan.tasks:
        tid = task["task_id"]
        eng = task["engine"]
        if tid in {"input_validation", "governance_and_companion"}:
            ledgers.execution.append({"task_id": tid, "engine": eng, "state": TaskState.COMPLETED.value, "witness_id": f"wit:{plan.study_id}:{tid}"})
            continue
        rng = named_rng(study_id=plan.study_id, engine_id=eng, method_id=tid, master_seed=plan.seed)
        res = run_synthetic_engine_step(eng, plan.study_id, rng)
        engine_results[eng] = res.to_dict()
        ledgers.execution.append({"task_id": tid, "engine": eng, "state": TaskState.COMPLETED.value, "witness_id": f"wit:{plan.study_id}:{eng}"})
        ledgers.statistical.append(res.to_dict())
        ledgers.identification.append({
            "result_id": res.result_id,
            "estimand": res.estimand,
            "identification_state": res.identification_state.value,
            "assumptions": list(res.assumption_ids),
        })
        graph.add_node(f"method:{res.method_id}", EvidenceNodeType.METHOD, res.method_id)
        graph.add_node(f"result:{res.result_id}", EvidenceNodeType.RESULT, res.result_id)
        graph.add_edge(f"result:{res.result_id}", f"method:{res.method_id}", EvidenceEdgeType.DERIVED_FROM)
        for ds_entry in ledgers.data:
            graph.add_edge(f"result:{res.result_id}", f"ds:{ds_entry['dataset_id']}", EvidenceEdgeType.READS)
        for obl in res.obligation_ids:
            if obl not in open_obligations:
                open_obligations.append(obl)

    indep_summary = graph.count_independent_primary_datasets()
    ledgers.independence.append(indep_summary)
    if indep_summary["total_analysis_methods"] > indep_summary["independent_primary_datasets"]:
        contradictions.record(
            ContradictionCategory.SAMPLE_DEPENDENCE,
            plan.study_id,
            tuple(plan.enabled_engines),
            "Multiple analytical engines read shared primary dataset(s); method count does not increment independent replication.",
        )

    axes = EvidenceAxes(
        entity_id=plan.study_id,
        a1_data_availability="OBSERVED",
        a3_genetic_association="SUPPORTED_WITHIN_MODEL" if plan.enabled_engines else "NOT_EVALUATED",
        a4_genetic_architecture="SUPPORTED_WITHIN_MODEL" if "ldsc" in engine_results else "NOT_EVALUATED",
        a5_gene_pathway_association="SUPPORTED_WITHIN_MODEL" if "magma" in engine_results else "NOT_EVALUATED",
        a6_molecular_association="SUPPORTED_WITHIN_MODEL" if "twas" in engine_results else "NOT_EVALUATED",
        a8_colocalization="SUPPORTED_WITHIN_MODEL" if "coloc" in engine_results else "NOT_EVALUATED",
        a9_causal_identification="MODEL_CONDITIONAL_UNRESOLVED",
        a10_biological_context="ADJUDICATED" if "cgr" in engine_results else "NOT_EVALUATED",
        a11_independent_replication="NOT_ESTABLISHED",
        a12_clinical_evidence="NOT_EVALUATED",
        bar_increment=BAR_INCREMENT,
    )
    ledgers.claims.append({"entity_id": plan.study_id, "claim_ceiling": "MODEL_CONDITIONAL", "bar_increment": BAR_INCREMENT})

    gates = evaluate_platform_gates(profile="integrated")
    ledgers.validation.append(gates)

    bundle_data = {
        "plan": plan.to_dict(),
        "ledgers": ledgers.to_dict(),
        "evidence": {
            "graph": graph.to_dict(),
            "contradictions": contradictions.to_list(),
            "open_obligations": open_obligations,
            "adjudication": axes.to_dict(),
        },
        "validation": {"gates": gates},
    }

    # Write EG-030 directory structure
    _write_json(out / "study_manifest.frozen.json", plan.normalized_manifest)
    _write_json(out / "execution_plan.json", plan.to_dict())
    _write_json(out / "environment.json", {
        "platform_version": __version__,
        "sis_target": ENTER_SIS_VERSION,
        "python": sys.version.split()[0],
        "os": platform.platform(),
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

    # Compute complete checksums.sha256 & bundle_manifest.json (EG-030 / MR-409)
    checksums: dict[str, str] = {}
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name not in {"checksums.sha256", "bundle_manifest.json"}:
            rel = p.relative_to(out).as_posix()
            checksums[rel] = _sha256_file(p)

    _write_json(out / "bundle_manifest.json", {
        "schema": "ENTER-SIS-3.0/ReproducibilityBundle",
        "study_id": plan.study_id,
        "plan_digest": plan.plan_digest,
        "file_count": len(checksums),
        "reproducibility_level": "R2",
        "bar_increment": BAR_INCREMENT,
    })
    checksums["bundle_manifest.json"] = _sha256_file(out / "bundle_manifest.json")
    lines = [f"{digest}  {rel}" for rel, digest in sorted(checksums.items())]
    (out / "checksums.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {"output_dir": str(out), "plan_digest": plan.plan_digest, "bundle_data": bundle_data}


def verify_bundle(bundle_dir: str | Path) -> dict[str, Any]:
    """Verify EG-030 bundle completeness, checksums (EG-MT-013), and witness accounting (EG-MT-028)."""
    out = Path(bundle_dir)
    errors: list[str] = []
    cs_file = out / "checksums.sha256"
    if not cs_file.exists():
        return {"ok": False, "reproducibility_level": "R0", "errors": ["Missing checksums.sha256"]}

    recorded: dict[str, str] = {}
    for line in cs_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        recorded[rel] = digest

    # Every file in bundle must have a checksum entry (EG-MT-013)
    actual_files = {
        p.relative_to(out).as_posix()
        for p in out.rglob("*")
        if p.is_file() and p.name != "checksums.sha256"
    }
    missing_entries = sorted(actual_files - set(recorded.keys()))
    if missing_entries:
        errors.append(f"Files missing from checksums.sha256: {missing_entries}")

    for rel, expected_digest in recorded.items():
        fp = out / rel
        if not fp.exists():
            errors.append(f"Recorded file missing on disk: {rel}")
        elif _sha256_file(fp) != expected_digest:
            errors.append(f"SHA-256 mismatch for {rel}")

    # Witness completeness check (EG-MT-028)
    exec_path = out / "ledgers" / "execution.json"
    if exec_path.exists():
        exec_entries = json.loads(exec_path.read_text(encoding="utf-8"))
        for e in exec_entries:
            if not e.get("witness_id"):
                errors.append(f"Missing execution witness for task {e.get('task_id')}")
    else:
        errors.append("Missing ledgers/execution.json")

    level = "R3" if not errors else "R0"
    return {"ok": len(errors) == 0, "reproducibility_level": level, "verified_files": len(recorded), "errors": errors}


def replay_bundle(bundle_dir: str | Path, replay_dir: str | Path) -> dict[str, Any]:
    """Numerical replay of a frozen study manifest (EG-MT-030 / R5)."""
    out = Path(bundle_dir)
    frozen = json.loads((out / "study_manifest.frozen.json").read_text(encoding="utf-8"))
    plan = compile_plan(frozen)
    rerun = run_study_plan(plan, replay_dir)
    orig_stat = json.loads((out / "ledgers" / "statistical.json").read_text(encoding="utf-8"))
    new_stat = rerun["bundle_data"]["ledgers"]["statistical"]
    exact_match = orig_stat == new_stat
    return {
        "ok": exact_match,
        "reproducibility_level": "R5" if exact_match else "R4_DIVERGED",
        "plan_digest_match": plan.plan_digest == json.loads((out / "execution_plan.json").read_text(encoding="utf-8"))["plan_digest"],
    }

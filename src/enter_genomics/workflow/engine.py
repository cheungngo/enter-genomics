"""DAG workflow executor, reproducibility bundle writer, and verifier (EG-018 / EG-030 / EG-722–727 / EG-901–912)."""

from __future__ import annotations

import hashlib
import json
import platform
import sys
import time
from enum import Enum
from pathlib import Path
from typing import Any

from enter_genomics.capabilities import discover_capabilities
from enter_genomics.companion import build_companion_model, render_companion_html
from enter_genomics.contracts.evidence_decision import (
    DigestScope,
    EvidenceAxisDecision,
    EvidenceDirection,
    ObservationStatus,
    TypedArtifactDigest,
    ValidationStatus,
)
from enter_genomics.contracts.execution import EngineExecutionRequest
from enter_genomics.evidence import (
    ContradictionCategory,
    ContradictionLog,
    EvidenceAxes,
    EvidenceEdgeType,
    EvidenceGraph,
    EvidenceNodeType,
    SevenLedgerSuite,
)
from enter_genomics.evidence.claim_policy import evaluate_result_claim_ceiling
from enter_genomics.governance import evaluate_platform_gates
from enter_genomics.version import BAR_INCREMENT, ENTER_SIS_VERSION, __version__
from enter_genomics.workflow.abstention import (
    AbstentionReason,
    AbstentionRecord,
    AttemptOutcome,
    ComputationAttempt,
)
from enter_genomics.workflow.dispatch import dispatch_engine_task
from enter_genomics.workflow.manifest import FrozenExecutionPlan, compile_plan
from enter_genomics.workflow.rng import named_rng


class TaskState(str, Enum):
    REGISTERED = "registered"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    ABSTAINED = "abstained"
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


def _result_claim_ceiling(payload: dict[str, Any]) -> str:
    """Exhaustively derive per-result claim ceiling from observation, experimental, and identification states (EG-905 / EG-912)."""
    return evaluate_result_claim_ceiling(payload)


def _infer_evidence_direction(payload: dict[str, Any]) -> EvidenceDirection:
    """Distinguish supportive evidence from null, inconclusive, or contradictory observations (EG-901)."""
    explicit = payload.get("evidence_direction")
    if explicit is not None:
        try:
            return EvidenceDirection(str(explicit).upper())
        except ValueError:
            return EvidenceDirection.INCONCLUSIVE

    val = payload.get("value")
    if isinstance(val, dict):
        if "evidence_direction" in val:
            try:
                return EvidenceDirection(str(val["evidence_direction"]).upper())
            except ValueError:
                return EvidenceDirection.INCONCLUSIVE
        if val.get("diagnostic_failed") is True or val.get("null_result") is True:
            return EvidenceDirection.INCONCLUSIVE
        if val.get("contradicts") is True:
            return EvidenceDirection.CONTRADICTS
        # Support requires an explicit hypothesis policy threshold or explicit direction (PLAN-007).
        if "pp_h4" in val and "policy_pp_h4_threshold" in val:
            return EvidenceDirection.SUPPORTS if float(val["pp_h4"]) >= float(val["policy_pp_h4_threshold"]) else EvidenceDirection.INCONCLUSIVE
    return EvidenceDirection.INCONCLUSIVE


def _infer_validation_status(payload: dict[str, Any]) -> ValidationStatus:
    vs = str(payload.get("validation_state", "NOT_VALIDATED")).upper()
    if vs in {"INVALID", "FAILED"}:
        return ValidationStatus.INVALID
    if vs in {"ANALYTICALLY_VERIFIED", "REFERENCE_COMPARED", "CALIBRATED_WITHIN_SCOPE"}:
        return ValidationStatus.VALIDATED_FOR_SCOPE
    if vs == "COMPUTED_UNVALIDATED":
        return ValidationStatus.MODEL_CONDITIONAL
    return ValidationStatus.UNVALIDATED


def _axis_state_for_engine(engine_key: str, task_results: dict[str, Any], supported_label: str = "SUPPORTED_WITHIN_MODEL") -> str:
    """Derive EvidenceAxes state from observation, evidence direction, and validation status (EG-901).

    An observed null, inconclusive, or invalid result never produces a supportive axis state.
    """
    matching = [
        p for p in task_results.values()
        if str(p.get("engine", "")).lower().endswith(engine_key) or str(p.get("engine", "")).lower() == engine_key
    ]
    if not matching:
        return "NOT_EVALUATED"

    observed = [p for p in matching if str(p.get("observation_state", "")) == "OBSERVED"]
    if not observed:
        return "UNOBSERVED_OR_ABSTAINED"

    decisions = [
        EvidenceAxisDecision(
            axis_name=engine_key,
            observation_status=ObservationStatus.OBSERVED,
            evidence_direction=_infer_evidence_direction(p),
            validation_status=_infer_validation_status(p),
        )
        for p in observed
    ]
    if any(d.validation_status == ValidationStatus.INVALID for d in decisions):
        return "INVALID_DIAGNOSTIC"
    if any(d.evidence_direction == EvidenceDirection.CONTRADICTS for d in decisions):
        return "CONTRADICTED"
    if any(d.evidence_direction == EvidenceDirection.SUPPORTS and d.validation_status != ValidationStatus.UNVALIDATED for d in decisions):
        return supported_label
    return "OBSERVED_INCONCLUSIVE"


def run_study_plan(
    plan: FrozenExecutionPlan,
    output_dir: str | Path,
    *,
    empirical_runners: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute a compiled study plan and write the full EG-030 reproducibility bundle."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    ledgers = SevenLedgerSuite()
    graph = EvidenceGraph()
    contradictions = ContradictionLog()
    open_obligations: list[str] = []

    # L1 Data ledger & dataset nodes — strictly separate file content identity from config identity (EG-904)
    datasets = plan.normalized_manifest.get("data", {}).get("datasets", {})
    registered_dataset_ids: list[str] = []
    dataset_content_digests: dict[str, str | None] = {}
    for ds_name, ds_cfg in sorted(datasets.items()):
        ds_id = str(ds_cfg.get("dataset_id", ds_name)) if isinstance(ds_cfg, dict) else str(ds_name)
        registered_dataset_ids.append(ds_id)
        config_digest = hashlib.sha256(json.dumps(ds_cfg, sort_keys=True).encode("utf-8")).hexdigest()
        file_content_digest: str | None = None
        digest_scope = DigestScope.CONFIGURATION
        if isinstance(ds_cfg, dict) and ds_cfg.get("path"):
            p = Path(str(ds_cfg["path"]))
            if p.is_file():
                file_content_digest = _sha256_file(p)
                digest_scope = DigestScope.FILE_BYTES
        typed_digest = TypedArtifactDigest(
            artifact_id=ds_id,
            file_content_digest=file_content_digest,
            configuration_digest=config_digest,
            digest_scope=digest_scope,
        )
        dataset_content_digests[ds_id] = file_content_digest
        graph.add_node(
            f"ds:{ds_id}",
            EvidenceNodeType.DATASET,
            ds_name,
            content_digest=file_content_digest,  # EG-904: never substitute config_digest for file content identity
            metadata={
                "configuration_digest": config_digest,
                "digest_scope": digest_scope.value,
                "content_verified": typed_digest.content_verified,
            },
        )
        ledgers.data.append({
            "dataset_id": ds_id,
            "role": ds_name,
            "file_content_digest": file_content_digest,
            "dataset_content_digest": file_content_digest,
            "configuration_digest": config_digest,
            "dataset_configuration_digest": config_digest,
            "digest_scope": digest_scope.value,
            "provenance_scope": "file_content_verified" if file_content_digest is not None else "configuration_only",
            "content_verified": typed_digest.content_verified,
        })

    task_results: dict[str, Any] = {}
    engine_results: dict[str, dict[str, Any]] = {}  # EG-903: lossless multi-result aggregation
    attempts: list[dict[str, Any]] = []
    abstentions: list[dict[str, Any]] = []

    for task in plan.tasks:
        tid = task["task_id"]
        eng = task["engine"]
        if tid in {"input_validation", "governance_and_companion"}:
            attempt = ComputationAttempt(
                attempt_id=f"att:{plan.study_id}:{tid}:1",
                task_id=tid,
                engine=eng,
                execution_mode=plan.mode,
                backend_kind="platform_builtin",
                outcome=AttemptOutcome.COMPLETED,
                input_artifact_ids=tuple(registered_dataset_ids) if tid == "input_validation" else (),
            )
            attempts.append(attempt.to_dict())
            ledgers.execution.append({
                "task_id": tid,
                "engine": eng,
                "execution_mode": plan.mode,
                "backend_kind": "platform_builtin",
                "state": TaskState.COMPLETED.value,
                "witness_id": f"wit:{plan.study_id}:{tid}",
                "input_artifact_ids": list(attempt.input_artifact_ids),
                "attempt": attempt.to_dict(),
            })
            continue

        declared_inputs = task.get("input_artifact_ids") or task.get("inputs")
        if isinstance(declared_inputs, list) and declared_inputs:
            task_input_ids = tuple(str(x) for x in declared_inputs)
            input_link_mode = "actually_read"
        else:
            task_input_ids = tuple(registered_dataset_ids)
            input_link_mode = "declared_study_dataset_fallback"

        req = EngineExecutionRequest(
            study_id=plan.study_id,
            task_id=tid,
            engine_id=eng,
            method_id=str(task.get("method_id", "")),
            method_version=str(task.get("method_version", "unspecified")),
            execution_mode=plan.mode,
            input_artifact_ids=task_input_ids,
            input_content_digests=tuple(dataset_content_digests.get(i) for i in task_input_ids),
            parameter_digest=hashlib.sha256(json.dumps(task, sort_keys=True).encode("utf-8")).hexdigest(),
            random_stream_id=f"{plan.study_id}:{eng}:{tid}:{plan.seed}",
        )

        t0 = time.perf_counter()
        rng = named_rng(study_id=plan.study_id, engine_id=eng, method_id=tid, master_seed=plan.seed)
        res, backend_kind = dispatch_engine_task(
            mode=plan.mode,
            engine=eng,
            task_id=tid,
            study_id=plan.study_id,
            rng=rng,
            empirical_runners=empirical_runners,
            execution_request=req,
        )
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        if isinstance(res, AbstentionRecord):
            abstentions.append(res.to_dict())
            attempt = ComputationAttempt(
                attempt_id=f"att:{plan.study_id}:{tid}:1",
                task_id=tid,
                engine=eng,
                execution_mode=plan.mode,
                backend_kind=backend_kind,
                outcome=AttemptOutcome.ABSTAINED,
                input_artifact_ids=task_input_ids,
                abstention=res,
                elapsed_ms=elapsed_ms,
            )
            attempts.append(attempt.to_dict())
            ledgers.execution.append({
                "task_id": tid,
                "engine": eng,
                "execution_mode": plan.mode,
                "backend_kind": backend_kind,
                "state": TaskState.ABSTAINED.value,
                "witness_id": f"wit:{plan.study_id}:{tid}",
                "input_artifact_ids": list(task_input_ids),
                "execution_request": req.to_dict(),
                "attempt": attempt.to_dict(),
            })
            ledgers.claims.append({
                "entity_id": f"{plan.study_id}:{tid}",
                "task_id": tid,
                "engine": eng,
                "claim_ceiling": "NO_SCIENTIFIC_CLAIM_ABSTAINED",
                "experimental": False,
                "bar_increment": BAR_INCREMENT,
            })
            continue

        payload = res.to_dict()
        payload["task_id"] = tid
        payload["execution_mode"] = plan.mode
        payload["backend_kind"] = backend_kind
        payload["input_artifact_ids"] = list(task_input_ids)
        task_results[tid] = payload

        # EG-903: Lossless multi-result engine aggregation (never overwrite prior tasks from same engine)
        bucket = engine_results.setdefault(eng, {"task_ids": [], "result_ids": [], "results": {}, "latest": None})
        bucket["task_ids"].append(tid)
        bucket["result_ids"].append(res.result_id)
        bucket["results"][tid] = payload
        bucket["latest"] = payload

        attempt = ComputationAttempt(
            attempt_id=f"att:{plan.study_id}:{tid}:1",
            task_id=tid,
            engine=eng,
            execution_mode=plan.mode,
            backend_kind=backend_kind,
            outcome=AttemptOutcome.COMPLETED,
            input_artifact_ids=task_input_ids,
            elapsed_ms=elapsed_ms,
        )
        attempts.append(attempt.to_dict())

        ledgers.execution.append({
            "task_id": tid,
            "engine": eng,
            "method_id": task.get("method_id", res.method_id),
            "execution_mode": plan.mode,
            "backend_kind": backend_kind,
            "state": TaskState.COMPLETED.value,
            "witness_id": f"wit:{plan.study_id}:{tid}",
            "input_artifact_ids": list(task_input_ids),
            "execution_request": req.to_dict(),
            "attempt": attempt.to_dict(),
        })
        ledgers.statistical.append(payload)
        ledgers.identification.append({
            "task_id": tid,
            "result_id": res.result_id,
            "estimand": res.estimand,
            "identification_state": res.identification_state.value,
            "assumptions": list(res.assumption_ids),
            "experimental": bool(res.experimental),
        })
        ledgers.claims.append({
            "entity_id": f"{plan.study_id}:{tid}",
            "task_id": tid,
            "result_id": res.result_id,
            "engine": eng,
            "claim_ceiling": _result_claim_ceiling(payload),
            "experimental": bool(res.experimental),
            "bar_increment": BAR_INCREMENT,
        })

        graph.add_node(f"method:{res.method_id}:{tid}", EvidenceNodeType.METHOD, res.method_id)
        graph.add_node(f"result:{res.result_id}:{tid}", EvidenceNodeType.RESULT, f"{res.result_id}:{tid}")
        graph.add_edge(f"result:{res.result_id}:{tid}", f"method:{res.method_id}:{tid}", EvidenceEdgeType.DERIVED_FROM)
        for ds_id in task_input_ids:
            if f"ds:{ds_id}" in graph.nodes:
                graph.add_edge(
                    f"result:{res.result_id}:{tid}",
                    f"ds:{ds_id}",
                    EvidenceEdgeType.READS,
                    detail=input_link_mode,
                )
        for obl in res.obligation_ids:
            if obl not in open_obligations:
                open_obligations.append(obl)

    indep_summary = graph.count_independent_primary_datasets()
    ledgers.independence.append(indep_summary)
    if indep_summary["total_analysis_methods"] > indep_summary["known_overlap_cluster_count"]:
        contradictions.record(
            ContradictionCategory.SAMPLE_DEPENDENCE,
            plan.study_id,
            tuple(plan.enabled_engines),
            "Multiple analytical tasks/engines read shared primary dataset(s); method count does not increment independent replication.",
        )

    observed_any = any(str(p.get("observation_state", "")) == "OBSERVED" for p in task_results.values())
    any_experimental = any(bool(p.get("experimental", False)) for p in task_results.values())
    # EG-901: Genetic association support requires actual supportive genetic evidence, not any observed task
    gen_assoc_state = _axis_state_for_engine("ldsc", task_results)
    if gen_assoc_state == "NOT_EVALUATED":
        gen_assoc_state = _axis_state_for_engine("magma", task_results)

    axes = EvidenceAxes(
        entity_id=plan.study_id,
        a1_data_availability="OBSERVED" if (ledgers.data and observed_any) else ("DECLARED_ONLY" if ledgers.data else "NOT_EVALUATED"),
        a3_genetic_association=gen_assoc_state,
        a4_genetic_architecture=_axis_state_for_engine("ldsc", task_results),
        a5_gene_pathway_association=_axis_state_for_engine("magma", task_results),
        a6_molecular_association=_axis_state_for_engine("twas", task_results),
        a8_colocalization=_axis_state_for_engine("coloc", task_results),
        a9_causal_identification="MODEL_CONDITIONAL_UNRESOLVED",
        a10_biological_context=_axis_state_for_engine("cgr", task_results, supported_label="ADJUDICATED"),
        a11_independent_replication=indep_summary["replication_status"],
        a12_clinical_evidence="NOT_EVALUATED",
        bar_increment=BAR_INCREMENT,
    )
    study_ceiling = "NO_SCIENTIFIC_CLAIM_UNOBSERVED"
    if observed_any:
        study_ceiling = "EXPERIMENTAL_INTERPRETATION_ONLY" if any_experimental else "MODEL_CONDITIONAL"
    ledgers.claims.append({
        "entity_id": plan.study_id,
        "scope": "study_summary",
        "claim_ceiling": study_ceiling,
        "experimental": any_experimental,
        "bar_increment": BAR_INCREMENT,
    })

    gates = evaluate_platform_gates(profile="integrated")
    ledgers.validation.append(gates)

    bundle_data = {
        "plan": plan.to_dict(),
        "ledgers": ledgers.to_dict(),
        "tasks": task_results,
        "engine_results": {k: {"task_ids": v["task_ids"], "result_ids": v["result_ids"]} for k, v in engine_results.items()},
        "attempts": attempts,
        "abstentions": abstentions,
        "evidence": {
            "graph": graph.to_dict(),
            "contradictions": contradictions.to_list(),
            "open_obligations": open_obligations,
            "adjudication": axes.to_dict(),
        },
        "validation": {"gates": gates},
    }

    # Write EG-030 directory structure (task-keyed authoritative + lossless engine index + legacy compatibility)
    _write_json(out / "study_manifest.frozen.json", plan.normalized_manifest)
    _write_json(out / "execution_plan.json", plan.to_dict())
    _write_json(out / "environment.json", {
        "platform_version": __version__,
        "sis_target": ENTER_SIS_VERSION,
        "python": sys.version.split()[0],
        "os": platform.platform(),
    })
    _write_json(out / "capabilities.json", {k: v.to_dict() for k, v in discover_capabilities().items()})
    for tid, payload in task_results.items():
        safe_tid = tid.replace("/", "_").replace(":", "_")
        _write_json(out / "tasks" / safe_tid / "result.json", payload)
    for eng, bucket in engine_results.items():
        _write_json(out / "engines" / eng / "results.json", bucket["results"])
        _write_json(out / "engines" / eng / "result.json", bucket["latest"])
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

    checksums: dict[str, str] = {}
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name not in {"checksums.sha256", "bundle_manifest.json"}:
            rel = p.relative_to(out).as_posix()
            checksums[rel] = _sha256_file(p)

    _write_json(out / "bundle_manifest.json", {
        "schema": "ENTER-SIS-3.0/ReproducibilityBundle",
        "study_id": plan.study_id,
        "plan_digest": plan.plan_digest,
        "execution_mode": plan.mode,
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

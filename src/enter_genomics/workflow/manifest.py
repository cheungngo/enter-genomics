"""ENTER-Genomics Study Manifest v1 loader, validator, and task-oriented frozen plan compiler (EG-017 + SHIELD)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from enter_genomics.version import ENTER_SIS_VERSION
from enter_genomics.workflow.dispatch import ExecutionMode, is_empirical_mode


class ManifestValidationError(ValueError):
    """Raised when a study manifest fails schema or scientific validation."""


VALID_EXECUTION_MODES: frozenset[str] = frozenset(m.value for m in ExecutionMode)


@dataclass(frozen=True)
class FrozenExecutionPlan:
    study_id: str
    title: str
    mode: str
    seed: int
    genome_build: str
    enabled_engines: tuple[str, ...]
    tasks: tuple[dict[str, Any], ...]
    normalized_manifest: dict[str, Any]
    plan_digest: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "study_id": self.study_id,
            "title": self.title,
            "mode": self.mode,
            "seed": self.seed,
            "genome_build": self.genome_build,
            "enabled_engines": list(self.enabled_engines),
            "tasks": list(self.tasks),
            "plan_digest": self.plan_digest,
        }


def load_manifest(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Study manifest not found: {p}")
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
            return yaml.safe_load(text)
        except ImportError as exc:
            raise ManifestValidationError("PyYAML is required to load .yaml manifests; use .json or install pyyaml.") from exc
    return json.loads(text)


def validate_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    if str(manifest.get("schema_version", "")) != "1.0":
        errors.append("schema_version must be '1.0'.")
    study = manifest.get("study")
    if not isinstance(study, dict) or not study.get("id"):
        errors.append("study.id is required.")
    data = manifest.get("data")
    if not isinstance(data, dict) or not data.get("genome_build"):
        errors.append("data.genome_build is required.")
    analysis = manifest.get("analysis")
    if not isinstance(analysis, dict) or not analysis:
        errors.append("analysis section must enable at least one engine or task.")
    gov = manifest.get("governance", {})
    if gov.get("experimental_promotion", False) is True:
        errors.append("governance.experimental_promotion=true is prohibited by ADR-005.")

    mode = str((study or {}).get("mode", ExecutionMode.SYNTHETIC_VALIDATION.value))
    if mode not in VALID_EXECUTION_MODES:
        errors.append(f"Unsupported study.mode {mode!r}; expected one of {sorted(VALID_EXECUTION_MODES)}.")

    # Validate explicit task list if provided
    explicit_tasks = (analysis or {}).get("tasks")
    if explicit_tasks is not None:
        if not isinstance(explicit_tasks, list) or not explicit_tasks:
            errors.append("analysis.tasks must be a non-empty list when provided.")
        else:
            seen_ids: set[str] = set()
            for idx, item in enumerate(explicit_tasks):
                if not isinstance(item, dict) or not item.get("task_id") or not item.get("engine"):
                    errors.append(f"analysis.tasks[{idx}] requires 'task_id' and 'engine'.")
                    continue
                tid = str(item["task_id"])
                if tid in seen_ids:
                    errors.append(f"Duplicate task_id in analysis.tasks: {tid!r}.")
                seen_ids.add(tid)

    # Check empirical dataset paths if mode is empirical (EG-MT-026 / SHIELD-INV-030)
    if is_empirical_mode(mode):
        datasets = (data or {}).get("datasets", {})
        for ds_name, ds_cfg in datasets.items():
            if isinstance(ds_cfg, dict) and ds_cfg.get("path"):
                if not Path(ds_cfg["path"]).exists():
                    errors.append(
                        f"Empirical dataset {ds_name!r} path does not exist ({ds_cfg['path']}); silent synthetic fallback is prohibited."
                    )
    return {"valid": len(errors) == 0, "errors": errors, "sis_target": ENTER_SIS_VERSION}


def compile_plan(manifest: dict[str, Any]) -> FrozenExecutionPlan:
    val = validate_manifest(manifest)
    if not val["valid"]:
        raise ManifestValidationError("; ".join(val["errors"]))
    study = manifest["study"]
    data = manifest["data"]
    analysis = manifest["analysis"]

    tasks: list[dict[str, Any]] = [
        {"task_id": "input_validation", "engine": "core", "method_id": "core.input.validate", "depends_on": []},
    ]

    explicit_tasks = analysis.get("tasks")
    if isinstance(explicit_tasks, list) and explicit_tasks:
        seen_engines: list[str] = []
        for t in explicit_tasks:
            eng = str(t["engine"])
            if eng not in seen_engines:
                seen_engines.append(eng)
            deps = list(t.get("depends_on", ["input_validation"]))
            if "input_validation" not in deps:
                deps = ["input_validation", *deps]
            tasks.append({
                "task_id": str(t["task_id"]),
                "engine": eng,
                "method_id": str(t.get("method_id", f"{eng}.{t['task_id']}")),
                "research_program_id": t.get("research_program_id"),
                "depends_on": deps,
                "config": dict(t.get("config", {})),
            })
        enabled = tuple(seen_engines)
    else:
        engine_order = ["ldsc", "magma", "twas", "coloc", "mr", "prs", "cgr"]
        enabled = tuple(e for e in engine_order if isinstance(analysis.get(e), dict) and analysis[e].get("enabled", False))
        for e in enabled:
            deps = ["input_validation"]
            if e == "coloc" and "twas" in enabled:
                deps.append("twas")
            if e == "mr":
                if "ldsc" in enabled:
                    deps.append("ldsc")
                if "coloc" in enabled:
                    deps.append("coloc")
            if e == "cgr":
                deps.extend([x for x in enabled if x != "cgr"])
            tasks.append({
                "task_id": e,
                "engine": e,
                "method_id": f"{e}.default",
                "depends_on": deps,
                "config": analysis[e],
            })

    tasks.append({
        "task_id": "governance_and_companion",
        "engine": "enter-genomics",
        "method_id": "governance.finalize",
        "depends_on": [t["task_id"] for t in tasks],
    })

    normalized = {
        "schema_version": "1.0",
        "study": study,
        "scientific_interface": manifest.get("scientific_interface", {"target": f"ENTER-SIS-{ENTER_SIS_VERSION}"}),
        "data": data,
        "analysis": analysis,
        "governance": manifest.get("governance", {
            "preserve_missingness": True,
            "require_execution_witnesses": True,
            "require_overlap_audit": True,
            "prohibit_silent_fallback": True,
            "experimental_promotion": False,
        }),
        "reporting": manifest.get("reporting", {"companion": True, "offline": True, "modes": ["grounded", "develop", "plain"]}),
    }
    normalized = json.loads(json.dumps(normalized, sort_keys=True))
    digest = hashlib.sha256(json.dumps({"manifest": normalized, "tasks": tasks}, sort_keys=True).encode("utf-8")).hexdigest()
    return FrozenExecutionPlan(
        study_id=str(study["id"]),
        title=str(study.get("title", study["id"])),
        mode=str(study.get("mode", ExecutionMode.SYNTHETIC_VALIDATION.value)),
        seed=int(study.get("seed", 2026)),
        genome_build=str(data["genome_build"]),
        enabled_engines=enabled,
        tasks=tuple(tasks),
        normalized_manifest=normalized,
        plan_digest=digest,
    )

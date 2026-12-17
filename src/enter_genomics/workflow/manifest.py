"""ENTER-Genomics Study Manifest v1 loader, multi-stage validator, and deeply immutable plan compiler (BUG-002 / BUG-003)."""

from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping

from enter_genomics.errors import BundleIntegrityError, ManifestParseError, ManifestValidationError
from enter_genomics.version import ENTER_SIS_VERSION, __version__

SUPPORTED_SCHEMA_VERSIONS: frozenset[str] = frozenset({"1.0"})
SUPPORTED_EXECUTION_MODES: frozenset[str] = frozenset({"synthetic_validation", "empirical"})
RECOGNIZED_ENGINES: tuple[str, ...] = ("ldsc", "magma", "twas", "coloc", "mr", "cgr")
ALLOWED_TOP_LEVEL_KEYS: frozenset[str] = frozenset({
    "schema_version",
    "study",
    "scientific_interface",
    "data",
    "analysis",
    "governance",
    "reporting",
})
ALLOWED_REPORTING_MODES: frozenset[str] = frozenset({"grounded", "develop", "plain"})
PLAN_DIGEST_VERSION = "sha256-v1"


def _freeze_value(value: Any) -> Any:
    """Recursively convert dicts/lists into deeply immutable MappingProxyType/tuple structures."""
    if isinstance(value, Mapping):
        return MappingProxyType({str(k): _freeze_value(v) for k, v in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze_value(v) for v in value)
    return copy.deepcopy(value)


def _thaw_value(value: Any) -> Any:
    """Recursively convert immutable plan structures back to JSON-serializable plain Python objects."""
    if isinstance(value, Mapping):
        return {str(k): _thaw_value(v) for k, v in value.items()}
    if isinstance(value, tuple):
        return [_thaw_value(v) for v in value]
    return copy.deepcopy(value)


def _canonical_plan_digest(normalized_manifest: Mapping[str, Any], tasks: tuple[Mapping[str, Any], ...]) -> str:
    payload = {
        "digest_version": PLAN_DIGEST_VERSION,
        "manifest": _thaw_value(normalized_manifest),
        "tasks": _thaw_value(tasks),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class FrozenExecutionPlan:
    study_id: str
    title: str
    mode: str
    seed: int
    genome_build: str
    enabled_engines: tuple[str, ...]
    tasks: tuple[Mapping[str, Any], ...]
    normalized_manifest: Mapping[str, Any]
    plan_digest: str
    digest_version: str = PLAN_DIGEST_VERSION
    platform_version: str = __version__

    def verify_digest(self) -> bool:
        expected = _canonical_plan_digest(self.normalized_manifest, self.tasks)
        if expected != self.plan_digest:
            raise BundleIntegrityError(
                f"Execution plan digest mismatch: expected {expected}, recorded {self.plan_digest}.",
                code="EG_PLAN_DIGEST_MISMATCH",
                stage="plan_verification",
            )
        return True

    def to_dict(self) -> dict[str, Any]:
        return {
            "study_id": self.study_id,
            "title": self.title,
            "mode": self.mode,
            "seed": self.seed,
            "genome_build": self.genome_build,
            "enabled_engines": list(self.enabled_engines),
            "tasks": _thaw_value(self.tasks),
            "plan_digest": self.plan_digest,
            "digest_version": self.digest_version,
            "platform_version": self.platform_version,
        }


def load_manifest(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Study manifest not found: {p}")
    text = p.read_text(encoding="utf-8")
    try:
        if p.suffix.lower() in {".yaml", ".yml"}:
            try:
                import yaml  # type: ignore
            except ImportError as exc:
                raise ManifestValidationError(
                    "PyYAML is required to load .yaml manifests; use .json or install pyyaml.",
                    code="EG_MANIFEST_YAML_MISSING",
                    stage="manifest_load",
                ) from exc
            parsed = yaml.safe_load(text)
        else:
            parsed = json.loads(text)
    except ManifestValidationError:
        raise
    except Exception as exc:
        raise ManifestParseError(
            f"Failed to parse study manifest {p}: {exc}",
            code="EG_MANIFEST_PARSE_001",
            stage="manifest_parse",
        ) from exc
    if not isinstance(parsed, dict):
        raise ManifestValidationError(
            "Study manifest root must be a JSON/YAML object.",
            code="EG_MANIFEST_ROOT_TYPE",
            stage="manifest_parse",
        )
    return parsed


def _add_err(structured: list[dict[str, str]], code: str, field: str, message: str) -> None:
    structured.append({"code": code, "field": field, "message": message})


def validate_manifest(manifest: Any, *, base_dir: str | Path | None = None) -> dict[str, Any]:
    """Multi-stage manifest validator returning both structured error objects and string messages."""
    structured: list[dict[str, str]] = []

    # Stage 1: Root structure
    if not isinstance(manifest, Mapping):
        _add_err(structured, "EG_MANIFEST_000", "$", "Manifest must be a mapping/object.")
        return {
            "valid": False,
            "errors": [e["message"] for e in structured],
            "structured_errors": structured,
            "sis_target": ENTER_SIS_VERSION,
        }

    unknown_top = sorted(set(manifest.keys()) - ALLOWED_TOP_LEVEL_KEYS)
    if unknown_top:
        _add_err(
            structured,
            "EG_MANIFEST_011",
            "$",
            f"Unrecognized top-level manifest keys: {', '.join(unknown_top)}.",
        )

    # Stage 2: Schema version
    schema_ver = manifest.get("schema_version")
    if not isinstance(schema_ver, str) or schema_ver not in SUPPORTED_SCHEMA_VERSIONS:
        _add_err(
            structured,
            "EG_MANIFEST_002",
            "schema_version",
            f"Unsupported or missing schema_version {schema_ver!r}; supported: {sorted(SUPPORTED_SCHEMA_VERSIONS)}.",
        )

    # Stage 3: Study block & mandatory explicit execution mode
    study = manifest.get("study")
    mode: str | None = None
    if not isinstance(study, Mapping):
        _add_err(structured, "EG_MANIFEST_003", "study", "study section must be an object containing id and mode.")
    else:
        sid = study.get("id")
        if not isinstance(sid, str) or not sid.strip():
            _add_err(structured, "EG_MANIFEST_003", "study.id", "study.id must be a non-empty string.")
        raw_mode = study.get("mode")
        if not isinstance(raw_mode, str) or not raw_mode.strip():
            _add_err(
                structured,
                "EG_MANIFEST_004",
                "study.mode",
                f"study.mode is mandatory and must be one of {sorted(SUPPORTED_EXECUTION_MODES)}.",
            )
        elif raw_mode not in SUPPORTED_EXECUTION_MODES:
            _add_err(
                structured,
                "EG_MANIFEST_004",
                "study.mode",
                f"Unsupported study.mode {raw_mode!r}; supported: {sorted(SUPPORTED_EXECUTION_MODES)}.",
            )
        else:
            mode = raw_mode

        if "seed" in study:
            seed = study["seed"]
            if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
                _add_err(structured, "EG_MANIFEST_005", "study.seed", "study.seed must be a non-negative integer.")

    # Stage 4: Data block & dataset contracts
    data = manifest.get("data")
    if not isinstance(data, Mapping):
        _add_err(structured, "EG_MANIFEST_006", "data", "data section must be an object.")
    else:
        gb = data.get("genome_build")
        if not isinstance(gb, str) or not gb.strip():
            _add_err(structured, "EG_MANIFEST_006", "data.genome_build", "data.genome_build must be a non-empty string.")

        datasets = data.get("datasets")
        if not isinstance(datasets, Mapping) or len(datasets) == 0:
            _add_err(structured, "EG_MANIFEST_007", "data.datasets", "data.datasets must be a non-empty object.")
        else:
            resolve_root = Path(base_dir) if base_dir is not None else None
            for ds_name, ds_cfg in datasets.items():
                if not isinstance(ds_cfg, Mapping) or len(ds_cfg) == 0:
                    _add_err(
                        structured,
                        "EG_MANIFEST_007",
                        f"data.datasets.{ds_name}",
                        f"Dataset entry {ds_name!r} must be a non-empty object.",
                    )
                    continue
                if mode == "empirical":
                    raw_path = ds_cfg.get("path")
                    if not isinstance(raw_path, str) or not raw_path.strip():
                        _add_err(
                            structured,
                            "EG_MANIFEST_007",
                            f"data.datasets.{ds_name}.path",
                            f"Empirical dataset {ds_name!r} requires a non-empty 'path'; silent synthetic fallback is prohibited.",
                        )
                    else:
                        p = Path(raw_path)
                        if not p.is_absolute() and resolve_root is not None:
                            p = (resolve_root / p).resolve()
                        if not p.exists():
                            _add_err(
                                structured,
                                "EG_MANIFEST_007",
                                f"data.datasets.{ds_name}.path",
                                f"Empirical dataset {ds_name!r} path does not exist ({raw_path}); silent synthetic fallback is prohibited.",
                            )
                elif mode == "synthetic_validation":
                    if not any(ds_cfg.get(k) for k in ("dataset_id", "source", "path")):
                        _add_err(
                            structured,
                            "EG_MANIFEST_007",
                            f"data.datasets.{ds_name}",
                            f"Dataset {ds_name!r} must specify at least one of dataset_id, source, or path.",
                        )

    # Stage 5: Analysis block & engine recognition
    analysis = manifest.get("analysis")
    if not isinstance(analysis, Mapping) or len(analysis) == 0:
        _add_err(structured, "EG_MANIFEST_001", "analysis", "At least one recognized engine must be enabled.")
    else:
        unknown_engines = sorted(set(analysis.keys()) - set(RECOGNIZED_ENGINES))
        if unknown_engines:
            _add_err(
                structured,
                "EG_MANIFEST_008",
                "analysis",
                f"Unknown engine(s) in analysis: {', '.join(unknown_engines)}. Recognized: {', '.join(RECOGNIZED_ENGINES)}.",
            )
        enabled_count = 0
        for eng_name, eng_cfg in analysis.items():
            if eng_name not in RECOGNIZED_ENGINES:
                continue
            if not isinstance(eng_cfg, Mapping):
                _add_err(
                    structured,
                    "EG_MANIFEST_008",
                    f"analysis.{eng_name}",
                    f"Engine configuration for {eng_name!r} must be an object.",
                )
                continue
            enabled_val = eng_cfg.get("enabled", False)
            if not isinstance(enabled_val, bool):
                _add_err(
                    structured,
                    "EG_MANIFEST_008",
                    f"analysis.{eng_name}.enabled",
                    f"analysis.{eng_name}.enabled must be a boolean.",
                )
            elif enabled_val:
                enabled_count += 1
        if enabled_count == 0:
            _add_err(
                structured,
                "EG_MANIFEST_001",
                "analysis",
                "At least one recognized engine must be enabled.",
            )

    # Stage 6: Governance block
    if "governance" in manifest:
        gov = manifest["governance"]
        if not isinstance(gov, Mapping):
            _add_err(structured, "EG_MANIFEST_009", "governance", "governance section must be an object.")
        else:
            if gov.get("experimental_promotion", False) is True:
                _add_err(
                    structured,
                    "EG_MANIFEST_009",
                    "governance.experimental_promotion",
                    "governance.experimental_promotion=true is prohibited by ADR-005.",
                )
            if gov.get("prohibit_silent_fallback", True) is False:
                _add_err(
                    structured,
                    "EG_MANIFEST_010",
                    "governance.prohibit_silent_fallback",
                    "governance.prohibit_silent_fallback=false is prohibited.",
                )

    # Stage 7: Reporting block
    if "reporting" in manifest:
        rep = manifest["reporting"]
        if not isinstance(rep, Mapping):
            _add_err(structured, "EG_MANIFEST_012", "reporting", "reporting section must be an object.")
        elif "modes" in rep:
            modes = rep["modes"]
            if not isinstance(modes, (list, tuple)) or any(m not in ALLOWED_REPORTING_MODES for m in modes):
                _add_err(
                    structured,
                    "EG_MANIFEST_012",
                    "reporting.modes",
                    f"reporting.modes must be a list containing only {sorted(ALLOWED_REPORTING_MODES)}.",
                )

    return {
        "valid": len(structured) == 0,
        "errors": [e["message"] for e in structured],
        "structured_errors": structured,
        "sis_target": ENTER_SIS_VERSION,
    }


def compile_plan(manifest: Mapping[str, Any], *, base_dir: str | Path | None = None) -> FrozenExecutionPlan:
    """Validate, deep-copy, normalize, and freeze an immutable execution plan."""
    val = validate_manifest(manifest, base_dir=base_dir)
    if not val["valid"]:
        raise ManifestValidationError(
            "; ".join(val["errors"]),
            code=val["structured_errors"][0]["code"],
            stage="manifest_validation",
            details={"structured_errors": val["structured_errors"]},
        )

    # Deep copy immediately so caller mutations never leak into the compiled plan (BUG-003)
    src = copy.deepcopy(dict(manifest))
    study = src["study"]
    data = src["data"]
    analysis = src["analysis"]

    enabled = tuple(
        e for e in RECOGNIZED_ENGINES
        if isinstance(analysis.get(e), dict) and analysis[e].get("enabled", False) is True
    )

    tasks_raw: list[dict[str, Any]] = [
        {"task_id": "input_validation", "engine": "core", "depends_on": [], "config": {}},
    ]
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
        tasks_raw.append({
            "task_id": e,
            "engine": e,
            "depends_on": deps,
            "config": copy.deepcopy(analysis[e]),
        })
    tasks_raw.append({
        "task_id": "governance_and_companion",
        "engine": "enter-genomics",
        "depends_on": [t["task_id"] for t in tasks_raw],
        "config": {},
    })

    normalized_raw = {
        "schema_version": str(src["schema_version"]),
        "study": study,
        "scientific_interface": src.get("scientific_interface", {"target": f"ENTER-SIS-{ENTER_SIS_VERSION}"}),
        "data": data,
        "analysis": analysis,
        "governance": src.get("governance", {
            "preserve_missingness": True,
            "require_execution_witnesses": True,
            "require_overlap_audit": True,
            "prohibit_silent_fallback": True,
            "experimental_promotion": False,
        }),
        "reporting": src.get("reporting", {"companion": True, "offline": True, "modes": ["grounded", "develop", "plain"]}),
    }

    frozen_manifest = _freeze_value(normalized_raw)
    frozen_tasks = tuple(_freeze_value(t) for t in tasks_raw)
    digest = _canonical_plan_digest(frozen_manifest, frozen_tasks)

    return FrozenExecutionPlan(
        study_id=str(study["id"]),
        title=str(study.get("title", study["id"])),
        mode=str(study["mode"]),
        seed=int(study.get("seed", 2026)),
        genome_build=str(data["genome_build"]),
        enabled_engines=enabled,
        tasks=frozen_tasks,
        normalized_manifest=frozen_manifest,
        plan_digest=digest,
        digest_version=PLAN_DIGEST_VERSION,
        platform_version=__version__,
    )

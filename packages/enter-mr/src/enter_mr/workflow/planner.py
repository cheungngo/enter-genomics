"""MR-408: Authoritative ExecutionPlan compiled strictly from StudyManifest."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from enter_mr.contracts.manifest import StudyManifest, StudyMode
from enter_mr.ingest.covariance import UnknownOverlapPolicy
from enter_mr.instruments.selection import InstrumentSelectionMode, SelectionPolicy
from enter_mr.registry.methods import METHOD_REGISTRY


@dataclass(frozen=True)
class ExecutionPlan:
    study_id: str
    study_mode: str
    estimand_id: str
    scenario_id: str | None
    selection_policy: SelectionPolicy
    primary_methods: tuple[str, ...]
    sensitivity_methods: tuple[str, ...]
    weak_instrument_methods: tuple[str, ...]
    unknown_overlap_policy: UnknownOverlapPolicy
    backend_policy: str
    allow_silent_fallback: bool
    seed: int
    multiplicity_family_id: str
    multiplicity_method: str
    reporting_policy: dict[str, Any]
    manifest_sha256: str

    @property
    def all_estimation_methods(self) -> tuple[str, ...]:
        seen: list[str] = []
        for m in (*self.primary_methods, *self.sensitivity_methods):
            if m not in seen:
                seen.append(m)
        return tuple(seen)

    def to_dict(self) -> dict[str, Any]:
        return {
            "study_id": self.study_id,
            "study_mode": self.study_mode,
            "estimand_id": self.estimand_id,
            "scenario_id": self.scenario_id,
            "selection_policy": {
                "mode": self.selection_policy.mode.value,
                "p_threshold": self.selection_policy.p_threshold,
                "min_f_statistic": self.selection_policy.min_f_statistic,
                "freeze_before_outcome": self.selection_policy.freeze_before_outcome,
            },
            "primary_methods": list(self.primary_methods),
            "sensitivity_methods": list(self.sensitivity_methods),
            "weak_instrument_methods": list(self.weak_instrument_methods),
            "unknown_overlap_policy": self.unknown_overlap_policy.value,
            "backend_policy": self.backend_policy,
            "allow_silent_fallback": self.allow_silent_fallback,
            "seed": self.seed,
            "multiplicity_family_id": self.multiplicity_family_id,
            "multiplicity_method": self.multiplicity_method,
            "reporting_policy": self.reporting_policy,
            "manifest_sha256": self.manifest_sha256,
        }


_SELECTION_MODE_MAP: dict[str, InstrumentSelectionMode] = {
    "independent_discovery": InstrumentSelectionMode.INDEPENDENT_GWAS,
    "independent_gwas": InstrumentSelectionMode.INDEPENDENT_GWAS,
    "three_sample": InstrumentSelectionMode.THREE_SAMPLE,
    "ld_clumped": InstrumentSelectionMode.LD_CLUMPED,
    "conditional_associations": InstrumentSelectionMode.CONDITIONAL_ASSOCIATIONS,
    "cis_region": InstrumentSelectionMode.CIS_REGION,
    "genome_wide_model": InstrumentSelectionMode.GENOME_WIDE_MODEL,
    "fine_mapped": InstrumentSelectionMode.FINE_MAPPED,
    "externally_registered": InstrumentSelectionMode.EXTERNALLY_REGISTERED,
    "predeclared": InstrumentSelectionMode.EXTERNALLY_REGISTERED,
    "same_sample": InstrumentSelectionMode.LD_CLUMPED,
    "same_sample_gwas": InstrumentSelectionMode.LD_CLUMPED,
}


def compile_execution_plan(manifest: StudyManifest) -> ExecutionPlan:
    """Compile and validate an authoritative ExecutionPlan from StudyManifest (MR-408)."""
    raw = manifest.raw
    mode = manifest.study_mode

    # Validate estimator lists strictly without injecting silent defaults if explicitly empty
    est_cfg = raw.get("estimators", {})
    if not isinstance(est_cfg, dict):
        raise ValueError("Manifest 'estimators' section must be a mapping.")

    if "primary" in est_cfg:
        primary = tuple(str(x) for x in (est_cfg.get("primary") or ()))
    else:
        primary = ("ivw",)

    if "sensitivity" in est_cfg:
        sensitivity = tuple(str(x) for x in (est_cfg.get("sensitivity") or ()))
    else:
        sensitivity = ("egger", "weighted_median", "weighted_mode")

    if "weak_instrument" in est_cfg:
        weak_methods = tuple(str(x) for x in (est_cfg.get("weak_instrument") or ()))
    else:
        weak_methods = ("anderson_rubin",)

    if "primary" in est_cfg and len(primary) == 0 and len(sensitivity) == 0:
        raise ValueError(
            "Manifest declared empty estimator lists; ENTER-MR will not silently substitute defaults (MR-408)."
        )

    for m in (*primary, *sensitivity, *weak_methods):
        if m not in METHOD_REGISTRY:
            raise ValueError(f"Unknown estimator declared in manifest: {m!r} (MR-408).")

    # Selection policy from manifest
    sel_cfg = raw.get("selection", {})
    sel_mode_str = str(sel_cfg.get("mode", "independent_discovery")).lower()
    if sel_mode_str not in _SELECTION_MODE_MAP:
        raise ValueError(f"Unsupported selection.mode in manifest: {sel_mode_str!r}")
    sel_policy = SelectionPolicy(
        mode=_SELECTION_MODE_MAP[sel_mode_str],
        p_threshold=float(sel_cfg.get("p_threshold", 1e-3)),
        min_f_statistic=float(sel_cfg.get("min_f_statistic", 10.0)),
        freeze_before_outcome=bool(sel_cfg.get("freeze_before_outcome", True)),
    )

    # Sample overlap policy from manifest
    ov_cfg = raw.get("sample_overlap", {})
    ov_pol_str = str(ov_cfg.get("unknown_policy", "restrict_interpretation")).lower()
    try:
        ov_policy = UnknownOverlapPolicy(ov_pol_str)
    except ValueError as exc:
        raise ValueError(f"Unsupported sample_overlap.unknown_policy: {ov_pol_str!r}") from exc

    exec_cfg = raw.get("execution", {})
    mult_cfg = raw.get("multiplicity", {})
    rep_cfg = raw.get("reporting", {})

    scenario_id: str | None = None
    if mode in (StudyMode.SYNTHETIC_VALIDATION, StudyMode.CALIBRATION):
        scenario_id = str(
            raw.get("study", {}).get("scenario_id")
            or raw.get("synthetic", {}).get("scenario_id")
            or "SIM-002"
        )

    return ExecutionPlan(
        study_id=manifest.study_id,
        study_mode=mode.value,
        estimand_id=f"{manifest.estimand.exposure_id}->{manifest.estimand.outcome_id}",
        scenario_id=scenario_id,
        selection_policy=sel_policy,
        primary_methods=primary,
        sensitivity_methods=sensitivity,
        weak_instrument_methods=weak_methods,
        unknown_overlap_policy=ov_policy,
        backend_policy=str(exec_cfg.get("backend_policy", "explicit")),
        allow_silent_fallback=bool(exec_cfg.get("allow_silent_fallback", False)),
        seed=int(exec_cfg.get("seed", 2026)),
        multiplicity_family_id=str(mult_cfg.get("family_id", "primary")),
        multiplicity_method=str(mult_cfg.get("method", "holm")),
        reporting_policy=dict(rep_cfg) if isinstance(rep_cfg, dict) else {},
        manifest_sha256=manifest.sha256(),
    )

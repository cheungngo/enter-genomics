"""High-level Study API (EG-010)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from enter_genomics.companion import render_companion_html
from enter_genomics.workflow.engine import generate_derived_report, run_study_plan, verify_bundle
from enter_genomics.workflow.manifest import FrozenExecutionPlan, compile_plan, load_manifest, validate_manifest


@dataclass
class StudyResult:
    output_dir: Path
    plan_digest: str
    bundle_data: dict[str, Any]
    run_status: str = "COMPLETED"

    def _engine_result(self, engine_key: str) -> dict[str, Any]:
        for entry in self.bundle_data.get("ledgers", {}).get("statistical", []):
            if entry.get("engine") == engine_key or engine_key in str(entry.get("engine", "")):
                return entry
        return {"observation_state": "NOT_REQUESTED", "engine": engine_key}

    @property
    def genetic_architecture(self) -> dict[str, Any]:
        return self._engine_result("enter-ldsc")

    @property
    def gene_associations(self) -> dict[str, Any]:
        return self._engine_result("enter-magma")

    @property
    def molecular_associations(self) -> dict[str, Any]:
        return self._engine_result("enter-twas")

    @property
    def colocalization(self) -> dict[str, Any]:
        return self._engine_result("enter-coloc")

    @property
    def causal_identification(self) -> dict[str, Any]:
        return self._engine_result("enter-mr")

    @property
    def biological_context(self) -> dict[str, Any]:
        return self._engine_result("cgr-enter")

    @property
    def evidence_graph(self) -> dict[str, Any]:
        return self.bundle_data.get("evidence", {}).get("graph", {})

    @property
    def open_obligations(self) -> list[str]:
        return list(self.bundle_data.get("evidence", {}).get("open_obligations", []))

    def verify(self) -> dict[str, Any]:
        return verify_bundle(self.output_dir)

    def report(self, output: str | Path | None = None, *, mode: str = "grounded") -> Path:
        """Render a derived Scientific Companion report without mutating the immutable bundle (BUG-012)."""
        if output is not None:
            dest = Path(output)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(render_companion_html(self.bundle_data, mode=mode), encoding="utf-8")
            return dest
        return generate_derived_report(self.output_dir, mode=mode)


class Study:
    """Unified registered study interface (EG-010)."""

    def __init__(self, manifest: dict[str, Any], *, base_dir: Path | None = None) -> None:
        self.manifest = manifest
        self.base_dir = base_dir

    @classmethod
    def load(cls, path: str | Path) -> "Study":
        p = Path(path)
        return cls(load_manifest(p), base_dir=p.parent)

    def validate(self) -> dict[str, Any]:
        return validate_manifest(self.manifest, base_dir=self.base_dir)

    def plan(self) -> FrozenExecutionPlan:
        return compile_plan(self.manifest, base_dir=self.base_dir)

    def run(self, output_dir: str | Path) -> StudyResult:
        plan = self.plan()
        res = run_study_plan(plan, output_dir)
        return StudyResult(
            output_dir=Path(res["output_dir"]),
            plan_digest=res["plan_digest"],
            bundle_data=res["bundle_data"],
            run_status=str(res.get("run_status", "COMPLETED")),
        )

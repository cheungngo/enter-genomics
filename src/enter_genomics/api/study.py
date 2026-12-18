"""High-level Study API (EG-010)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from enter_genomics.companion import render_companion_html
from enter_genomics.workflow.engine import run_study_plan, verify_bundle
from enter_genomics.workflow.manifest import FrozenExecutionPlan, compile_plan, load_manifest, validate_manifest


@dataclass
class StudyResult:
    output_dir: Path
    plan_digest: str
    bundle_data: dict[str, Any]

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
        html_text = render_companion_html(self.bundle_data, mode=mode)
        dest = Path(output) if output is not None else (self.output_dir / "reporting" / "companion.html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html_text, encoding="utf-8")
        return dest


class Study:
    """Unified registered study interface (EG-010)."""

    def __init__(self, manifest: dict[str, Any]) -> None:
        self.manifest = manifest

    @classmethod
    def load(cls, path: str | Path) -> "Study":
        return cls(load_manifest(path))

    @classmethod
    def from_manifest(cls, path: str | Path) -> "Study":
        return cls.load(path)

    def validate(self) -> dict[str, Any]:
        return validate_manifest(self.manifest)

    def plan(self) -> FrozenExecutionPlan:
        return compile_plan(self.manifest)

    def run(self, output_dir: str | Path) -> StudyResult:
        plan = self.plan()
        res = run_study_plan(plan, output_dir)
        return StudyResult(
            output_dir=Path(res["output_dir"]),
            plan_digest=res["plan_digest"],
            bundle_data=res["bundle_data"],
        )

"""End-to-end registered study, companion HTML, and CLI tests (EG-010, EG-023, EG-024)."""

from __future__ import annotations

from pathlib import Path

from enter_genomics import Study
from enter_genomics.cli.main import main as cli_main
from enter_genomics.registry import find_repo_root


def test_end_to_end_study_api_and_companion(tmp_path: Path) -> None:
    root = find_repo_root()
    manifest_path = root / "studies" / "synthetic_end_to_end" / "study.json"
    study = Study.load(manifest_path)
    assert study.validate()["valid"] is True
    res = study.run(tmp_path / "demo_out")
    assert res.verify()["ok"] is True
    assert res.genetic_architecture["engine"] == "enter-ldsc"
    assert res.causal_identification["engine"] == "enter-mr"
    assert res.biological_context["value"]["clinical_evidence"] == "NOT_EVALUATED"
    html_path = res.report(tmp_path / "demo_out" / "reporting" / "companion.html", mode="grounded")
    html_text = html_path.read_text(encoding="utf-8")
    assert "BAR_INCREMENT = 0" in html_text
    assert "24 Reproducibility" in html_text


def test_cli_subcommands(tmp_path: Path) -> None:
    root = find_repo_root()
    manifest = str(root / "studies" / "synthetic_end_to_end" / "study.json")
    assert cli_main(["version"]) == 0
    assert cli_main(["doctor", "--json"]) == 0
    assert cli_main(["registry", "verify"]) == 0
    assert cli_main(["validate", manifest]) == 0
    assert cli_main(["plan", manifest]) == 0
    out_dir = str(tmp_path / "cli_run")
    assert cli_main(["run", manifest, "--out", out_dir]) == 0
    assert cli_main(["verify-ledger", out_dir]) == 0
    assert cli_main(["verify-gates", "--all"]) == 0
    assert cli_main(["lint-ast", str(root / "src")]) == 0
    assert cli_main(["benchmark", "--profile", "103e"]) == 0

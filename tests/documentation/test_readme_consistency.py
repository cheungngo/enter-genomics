"""DOC-019 / DOC-023 / DOC-024: Verify README drift check and example validation."""
from __future__ import annotations
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_no_documentation_drift() -> None:
    res = subprocess.run([sys.executable, str(ROOT / "tools/documentation/check_documentation_drift.py")], capture_output=True, text=True)
    assert res.returncode == 0, res.stdout + res.stderr


def test_documented_examples_valid() -> None:
    res = subprocess.run([sys.executable, str(ROOT / "tools/documentation/validate_examples.py")], capture_output=True, text=True)
    assert res.returncode == 0, res.stdout + res.stderr

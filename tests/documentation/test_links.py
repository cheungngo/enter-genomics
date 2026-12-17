"""DOC-001 / DOC-002 / DOC-010 / DOC-020: Validate internal links, document IDs, and llms.txt."""
from __future__ import annotations
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_validate_documentation_script() -> None:
    res = subprocess.run([sys.executable, str(ROOT / "tools/documentation/validate_documentation.py")], capture_output=True, text=True)
    assert res.returncode == 0, res.stdout + res.stderr


def test_llms_txt_and_full_exist() -> None:
    assert (ROOT / "llms.txt").exists()
    assert (ROOT / "llms-full.txt").exists()
    assert (ROOT / "AGENTS.md").exists()

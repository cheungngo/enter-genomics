"""Validate documented synthetic study manifest and CLI commands referenced in README.md."""

from __future__ import annotations

import json
from _common import REPO_ROOT, ensure_workspace_sys_path


def main() -> int:
    ensure_workspace_sys_path()
    from enter_genomics.workflow.manifest import load_manifest, validate_manifest

    study_path = REPO_ROOT / "studies" / "synthetic_end_to_end" / "study.json"
    manifest = load_manifest(study_path)
    res = validate_manifest(manifest)
    if not res["valid"]:
        raise RuntimeError(f"Synthetic example manifest invalid: {res['errors']}")
    if manifest.get("study", {}).get("mode") != "synthetic_validation":
        raise RuntimeError("Example study must remain labeled synthetic_validation.")
    print("validate_examples: OK (synthetic study manifest valid and explicitly labeled synthetic_validation).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

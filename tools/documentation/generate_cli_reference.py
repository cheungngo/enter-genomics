"""Generate docs/reference/cli.md deterministically from docs/catalog/cli.json."""

from __future__ import annotations

import json
from pathlib import Path

from _common import REPO_ROOT

CLI_JSON = REPO_ROOT / "docs" / "catalog" / "cli.json"
OUT_MD = REPO_ROOT / "docs" / "reference" / "cli.md"


def main() -> int:
    data = json.loads(CLI_JSON.read_text(encoding="utf-8"))
    lines = [
        "---",
        "document_id: REF-CLI-001",
        "title: ENTER-Genomics CLI Reference",
        "document_type: technical_reference",
        "component: ENTER-Genomics",
        "scope: repository",
        "status: active",
        'documentation_version: "1.0"',
        "source_revision: null",
        "keywords:",
        "  - cli",
        "  - commands",
        "  - enter-genomics",
        "related_documents:",
        "  - README.md",
        "  - docs/catalog/cli.json",
        "  - src/enter_genomics/cli/main.py",
        "---",
        "",
        "# ENTER-Genomics CLI Reference",
        "",
        "This reference is generated directly from `enter_genomics.cli.main.build_parser()` via `tools/documentation/generate_cli_reference.py`.",
        "",
        "## Command inventory",
        "",
        "| Command ID | Command | Arguments / Options | Source |",
        "|---|---|---|---|",
    ]
    for c in data["commands"]:
        arg_summary = ", ".join(
            ("/".join(a["option_strings"]) if a["option_strings"] else a["dest"])
            for a in c["arguments"]
        ) or "(none)"
        lines.append(f"| `{c['command_id']}` | `enter-genomics {c['name']}` | `{arg_summary}` | `{c['source']}` |")
    lines.append("")
    for c in data["commands"]:
        lines.extend([
            f"## {c['command_id']} — `enter-genomics {c['name']}`",
            "",
            f"- **Command ID:** `{c['command_id']}`",
            f"- **Syntax:** `{c['syntax']}`",
            f"- **Source:** `{c['source']}`",
            "",
        ])
        if c["arguments"]:
            lines.append("| Parameter | Option flags | Required | Default | Choices |")
            lines.append("|---|---|---|---|---|")
            for a in c["arguments"]:
                flags = ", ".join(a["option_strings"]) if a["option_strings"] else "(positional)"
                choices = ", ".join(str(x) for x in a["choices"]) if a["choices"] else "—"
                lines.append(f"| `{a['dest']}` | `{flags}` | `{a['required']}` | `{a['default']}` | `{choices}` |")
            lines.append("")
        else:
            lines.append("Takes no command-specific arguments or options.")
            lines.append("")
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Generated {OUT_MD.relative_to(REPO_ROOT).as_posix()} ({len(data['commands'])} commands).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

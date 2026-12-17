"""Study manifest loader, StudyMode contract, and canonical JSON normalizer (MR-405, MR-408)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from enter_mr.contracts.estimand import EstimandContract, EstimandKind
from enter_mr.contracts.missingness import BAR_INCREMENT


class StudyMode(str, Enum):
    """Explicit execution modes prohibiting silent synthetic substitution (MR-405)."""

    EMPIRICAL = "empirical"
    SYNTHETIC_VALIDATION = "synthetic_validation"
    CALIBRATION = "calibration"
    REFERENCE_COMPARISON = "reference_comparison"


class UnsupportedStudyModeError(ValueError):
    """Raised when a study manifest declares an unsupported execution mode."""


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    if val.startswith(("[", "{", "&", "*", "!")):
        raise ValueError(
            f"Unsupported YAML construct in standalone parser: {val!r}. "
            "Use canonical JSON or install the optional 'yaml' extra (PyYAML)."
        )
    low = val.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low in ("null", "none"):
        return None
    try:
        return int(val)
    except ValueError:
        pass
    try:
        return float(val)
    except ValueError:
        return val


def parse_simple_yaml(text: str) -> dict[str, Any]:
    """Deterministic parser for canonical JSON or documented simple block-YAML manifests (MR-408).

    If PyYAML is installed, full YAML 1.1 is supported; otherwise a strict documented block-YAML
    subset is parsed and unsupported constructs (tabs, anchors, flow collections) are rejected.
    """
    stripped = text.strip()
    if not stripped:
        raise ValueError("Manifest text is empty.")
    if stripped.startswith("{"):
        parsed = json.loads(stripped)
        if not isinstance(parsed, dict):
            raise ValueError("Manifest root must be a mapping.")
        return parsed

    try:
        import yaml  # type: ignore[import-not-found]

        loaded = yaml.safe_load(text)
        if not isinstance(loaded, dict):
            raise ValueError("Manifest root must be a mapping.")
        return loaded
    except ImportError:
        pass

    root: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(-1, root)]
    lines = text.splitlines()
    idx = 0
    while idx < len(lines):
        raw_line = lines[idx]
        idx += 1
        if "\t" in raw_line:
            raise ValueError(f"Tab indentation not supported in standalone YAML subset (line {idx}).")
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()

        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        container = stack[-1][1]

        if line.startswith("- "):
            item = _parse_scalar(line[2:])
            if not isinstance(container, list):
                raise ValueError(f"Unexpected list item at indent {indent}: {line!r}")
            container.append(item)
            continue

        if ":" not in line:
            raise ValueError(f"Invalid manifest line {idx}: {line!r}")
        key, _, rest = line.partition(":")
        key = key.strip()
        rest = rest.strip()
        if not isinstance(container, dict):
            raise ValueError(f"Expected mapping container for key {key!r}")

        if rest:
            container[key] = _parse_scalar(rest)
        else:
            next_is_list = False
            for j in range(idx, len(lines)):
                nxt = lines[j].strip()
                if not nxt or nxt.startswith("#"):
                    continue
                next_is_list = nxt.startswith("- ")
                break
            child: Any = [] if next_is_list else {}
            container[key] = child
            stack.append((indent, child))

    return root


@dataclass(frozen=True)
class StudyManifest:
    schema_version: str
    study_id: str
    mode: str
    bar_increment: int
    estimand: EstimandContract
    raw: dict[str, Any]

    @property
    def study_mode(self) -> StudyMode:
        try:
            return StudyMode(self.mode)
        except ValueError as exc:
            raise UnsupportedStudyModeError(f"Unsupported study.mode: {self.mode!r}") from exc

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StudyManifest:
        schema_version = str(data.get("schema_version", ""))
        if not schema_version:
            raise ValueError("Manifest missing required 'schema_version'.")
        study = data.get("study", {})
        if not isinstance(study, dict) or not study.get("id"):
            raise ValueError("Manifest missing required 'study.id'.")
        bar_inc = int(study.get("bar_increment", BAR_INCREMENT))
        if bar_inc != 0:
            raise ValueError("Standing invariant violated: study.bar_increment must be 0.")

        if "mode" not in study or not str(study.get("mode", "")).strip():
            raise ValueError(
                "Manifest missing required 'study.mode' (MR-405). "
                "Declare one of: empirical, synthetic_validation, calibration, reference_comparison."
            )
        mode_str = str(study["mode"]).strip()
        try:
            StudyMode(mode_str)
        except ValueError as exc:
            raise UnsupportedStudyModeError(f"Unsupported study.mode: {mode_str!r}") from exc

        est_raw = data.get("estimand", {})
        if not isinstance(est_raw, dict):
            raise ValueError("Manifest missing required 'estimand' section (ENT302).")
        estimand = EstimandContract(
            exposure_id=str(est_raw.get("exposure", "")),
            outcome_id=str(est_raw.get("outcome", "")),
            estimand_kind=EstimandKind(str(est_raw.get("type", "linear_total_effect"))),
            exposure_unit=str(est_raw.get("exposure_scale", "standard_deviation")),
            outcome_unit=str(est_raw.get("outcome_scale", "continuous")),
            population_id=str(est_raw.get("population", "unspecified")),
            time_horizon=str(est_raw.get("time_horizon", "lifetime_genetic_proxy")),
            conditioning_set=tuple(est_raw.get("conditioning_set", ())),
        )
        return cls(
            schema_version=schema_version,
            study_id=str(study["id"]),
            mode=mode_str,
            bar_increment=bar_inc,
            estimand=estimand,
            raw=data,
        )

    @classmethod
    def from_file(cls, path: str | Path) -> StudyManifest:
        text = Path(path).read_text(encoding="utf-8")
        return cls.from_dict(parse_simple_yaml(text))

    def canonical_json(self) -> str:
        return json.dumps(self.raw, sort_keys=True, separators=(",", ":"), default=str)

    def sha256(self) -> str:
        return hashlib.sha256(self.canonical_json().encode("utf-8")).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)

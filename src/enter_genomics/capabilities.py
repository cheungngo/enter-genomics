"""Dynamic engine capability discovery without eagerly importing optional heavy runtimes."""

from __future__ import annotations

import importlib
import importlib.util
from dataclasses import dataclass
from typing import Any

from enter_genomics.contracts.results import ImplementationAvailability
from enter_genomics.version import COMPONENT_BASELINES


@dataclass(frozen=True)
class EngineCapability:
    package_name: str
    module_name: str
    availability: ImplementationAvailability
    installed_version: str | None
    baseline_version: str
    role: str
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "package_name": self.package_name,
            "module_name": self.module_name,
            "availability": self.availability.value,
            "installed_version": self.installed_version,
            "baseline_version": self.baseline_version,
            "role": self.role,
            "error": self.error,
        }


def probe_engine(package_name: str) -> EngineCapability:
    meta = COMPONENT_BASELINES[package_name]
    mod_name = meta["module"]
    spec = importlib.util.find_spec(mod_name)
    if spec is None:
        return EngineCapability(
            package_name=package_name,
            module_name=mod_name,
            availability=ImplementationAvailability.NOT_INSTALLED,
            installed_version=None,
            baseline_version=meta["baseline_version"],
            role=meta["role"],
        )
    try:
        mod = importlib.import_module(mod_name)
        ver = getattr(mod, "__version__", None)
        return EngineCapability(
            package_name=package_name,
            module_name=mod_name,
            availability=ImplementationAvailability.AVAILABLE,
            installed_version=str(ver) if ver is not None else "unknown",
            baseline_version=meta["baseline_version"],
            role=meta["role"],
        )
    except Exception as exc:
        return EngineCapability(
            package_name=package_name,
            module_name=mod_name,
            availability=ImplementationAvailability.PROBE_FAILED,
            installed_version=None,
            baseline_version=meta["baseline_version"],
            role=meta["role"],
            error=f"{type(exc).__name__}: {exc}",
        )


def discover_capabilities() -> dict[str, EngineCapability]:
    return {pkg: probe_engine(pkg) for pkg in COMPONENT_BASELINES}

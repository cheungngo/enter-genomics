"""Lazy domain facades preserving all seven legacy namespaces (EG-009)."""

from __future__ import annotations

import importlib
from types import ModuleType
from typing import Any


class CapabilityUnavailableError(ImportError):
    """Raised when an optional domain engine is not installed in the active environment."""


class _LazyEngineProxy:
    def __init__(self, package_name: str, module_name: str) -> None:
        self._package_name = package_name
        self._module_name = module_name
        self._module: ModuleType | None = None

    def _load(self) -> ModuleType:
        if self._module is None:
            try:
                self._module = importlib.import_module(self._module_name)
            except ImportError as exc:
                raise CapabilityUnavailableError(
                    f"Optional ENTER-Genomics domain '{self._package_name}' ({self._module_name}) is not installed. "
                    f"Install via pip install 'enter-genomics[{self._package_name.split('-')[-1]}]' or workspace sync."
                ) from exc
        return self._module

    def __getattr__(self, item: str) -> Any:
        return getattr(self._load(), item)

    def __repr__(self) -> str:
        return f"<LazyEngineProxy {self._package_name} -> {self._module_name}>"


core = _LazyEngineProxy("enter-core", "enter_core")
ldsc = _LazyEngineProxy("enter-ldsc", "enter_ldsc")
magma = _LazyEngineProxy("enter-magma", "enter_magma")
twas = _LazyEngineProxy("enter-twas", "enter_twas")
coloc = _LazyEngineProxy("enter-coloc", "enter_coloc")
mr = _LazyEngineProxy("enter-mr", "enter_mr")
cgr = _LazyEngineProxy("cgr-enter", "cgr_enter")

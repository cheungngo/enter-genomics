"""Optional ENTER-Core compatibility probe (narrow ImportError delegation only)."""

from __future__ import annotations

import importlib
from typing import Any


def probe_enter_core() -> dict[str, Any]:
    try:
        mod = importlib.import_module("enter_core")
        return {
            "available": True,
            "version": getattr(mod, "__version__", "unknown"),
        }
    except ImportError:
        return {"available": False, "version": None}

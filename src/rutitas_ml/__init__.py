"""Rutitas ML - Machine Learning pipeline for route recommendation."""

from __future__ import annotations

__version__ = "0.1.0"
__author__ = "Rutitas ML Team"

# Lazy submodule imports to avoid pulling heavy dependencies (pandas, sklearn, etc.)
# at package import time. Submodules are loaded on first access.
import sys
from importlib import import_module
from types import ModuleType

_SUBMODULES = {
    "data": "rutitas_ml.data",
    "features": "rutitas_ml.features",
    "training": "rutitas_ml.training",
    "evaluation": "rutitas_ml.evaluation",
    "inference": "rutitas_ml.inference",
    "registry": "rutitas_ml.registry",
}

def __getattr__(name: str) -> ModuleType:
    if name in _SUBMODULES:
        module = import_module(_SUBMODULES[name])
        sys.modules[__name__ + "." + name] = module
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

def __dir__() -> list[str]:
    return list(_SUBMODULES.keys()) + ["__version__", "__author__"]

__all__ = list(_SUBMODULES.keys()) + ["__version__", "__author__"]

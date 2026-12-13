"""Rutitas ML - Machine Learning pipeline for route recommendation."""

__version__ = "0.1.0"
__author__ = "Rutitas ML Team"

# Main submodules
from rutitas_ml import data, features, training, evaluation, inference, registry

__all__ = [
    "data",
    "features",
    "training",
    "evaluation",
    "inference",
    "registry",
    "__version__",
]
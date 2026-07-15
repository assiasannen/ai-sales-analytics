"""Lightweight local model registry placeholders."""

from __future__ import annotations

from pathlib import Path


def register_model(model_path: Path, metadata: dict[str, object]) -> Path:
    """Register a model artifact after training has been implemented."""
    raise NotImplementedError("Model registration requires a trained model artifact.")

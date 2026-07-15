"""ML configuration placeholders."""

from __future__ import annotations

from pathlib import Path

from etl.config import get_settings


def get_model_dir() -> Path:
    """Return the directory where trained models will be stored."""
    return get_settings().model_dir

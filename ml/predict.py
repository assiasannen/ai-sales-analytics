"""Prediction interface placeholders."""

from __future__ import annotations

from typing import Any


def predict(model: object, records: Any) -> Any:
    """Run predictions after model signatures are defined."""
    raise NotImplementedError("Prediction requires a trained model and feature schema.")

"""Model evaluation placeholders."""

from __future__ import annotations

from typing import Any


def evaluate_model(model: object, dataset: Any) -> dict[str, float]:
    """Evaluate a model once the target metric and split strategy are known."""
    raise NotImplementedError("Model evaluation requires configured metrics and validation strategy.")

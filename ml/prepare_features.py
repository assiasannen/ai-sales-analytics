"""Feature preparation interfaces for future dataset-specific work."""

from __future__ import annotations

import pandas as pd


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """Prepare model features after the dataset schema is known."""
    raise NotImplementedError("Feature preparation requires the selected dataset schema.")

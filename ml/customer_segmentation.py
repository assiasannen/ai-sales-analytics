"""Customer segmentation placeholders."""

from __future__ import annotations

import pandas as pd


def build_rfm_features(df: pd.DataFrame) -> pd.DataFrame:
    """Build RFM features after customer, date, and monetary columns are mapped."""
    raise NotImplementedError("RFM features require customer, date, and monetary columns.")


def train_customer_segments(features: pd.DataFrame) -> object:
    """Train customer segments after feature preparation."""
    raise NotImplementedError("Segmentation requires prepared RFM or behavioral features.")

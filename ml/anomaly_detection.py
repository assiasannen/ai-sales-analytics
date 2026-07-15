"""Anomaly detection placeholders."""

from __future__ import annotations

import pandas as pd


def detect_sales_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Detect unusual sales movement after metrics and date grain are configured."""
    raise NotImplementedError("Anomaly detection requires configured sales metrics and time grain.")

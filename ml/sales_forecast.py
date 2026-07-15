"""Sales forecasting placeholders."""

from __future__ import annotations

import pandas as pd


def train_forecast_model(df: pd.DataFrame) -> object:
    """Train a revenue forecasting model after time and target columns are configured."""
    raise NotImplementedError("Forecast training requires date and revenue columns.")


def forecast_sales(model: object, future_periods: int) -> pd.DataFrame:
    """Forecast future sales periods using a trained model."""
    raise NotImplementedError("Forecasting requires a trained model and configured calendar grain.")

"""Generic dataframe profiling utilities."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


def _json_safe(value: Any) -> Any:
    """Convert pandas and numpy values to JSON-safe Python objects."""
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def profile_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    """Build a generic, JSON-serializable dataframe profile."""
    row_count = int(len(df))
    column_count = int(len(df.columns))
    missing_counts = df.isna().sum().astype(int).to_dict()
    missing_percentages = (
        (df.isna().mean() * 100).round(2).astype(float).to_dict() if row_count else {}
    )
    unique_counts = df.nunique(dropna=False).astype(int).to_dict()
    empty_columns = [column for column, count in missing_counts.items() if count == row_count]
    constant_columns = [column for column, count in unique_counts.items() if count <= 1]

    numeric_summary: dict[str, dict[str, Any]] = {}
    numeric_df = df.select_dtypes(include="number")
    if not numeric_df.empty:
        numeric_summary = json.loads(numeric_df.describe().round(4).to_json())

    profile = {
        "row_count": row_count,
        "column_count": column_count,
        "columns": list(map(str, df.columns.tolist())),
        "dtypes": {str(column): str(dtype) for column, dtype in df.dtypes.items()},
        "missing_values": {str(key): int(value) for key, value in missing_counts.items()},
        "missing_percentages": {str(key): float(value) for key, value in missing_percentages.items()},
        "duplicate_rows": int(df.duplicated().sum()),
        "unique_values": {str(key): int(value) for key, value in unique_counts.items()},
        "empty_columns": empty_columns,
        "constant_columns": constant_columns,
        "numeric_summary": numeric_summary,
        "sample_rows": json.loads(df.head(5).to_json(orient="records", date_format="iso")),
    }
    logger.info("Profiled dataframe with %s rows and %s columns", row_count, column_count)
    return profile


def profile_to_json(profile: dict[str, Any]) -> str:
    """Serialize a dataframe profile to formatted JSON."""
    return json.dumps(profile, indent=2, ensure_ascii=True, default=_json_safe)


def write_profile_json(profile: dict[str, Any], output_path: str | Path) -> Path:
    """Write a dataframe profile to disk."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(profile_to_json(profile), encoding="utf-8")
    logger.info("Wrote profile to %s", path)
    return path

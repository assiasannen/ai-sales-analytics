"""Technical dataframe validation utilities."""

from __future__ import annotations

import logging
from dataclasses import asdict, dataclass, field

import pandas as pd

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class ValidationResult:
    """Structured technical validation result."""

    is_valid: bool
    row_count: int
    column_count: int
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    empty_columns: list[str] = field(default_factory=list)
    constant_columns: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-friendly dictionary."""
        return asdict(self)


def validate_dataframe(df: pd.DataFrame) -> dict[str, object]:
    """Validate a dataframe technically without business-column assumptions."""
    errors: list[str] = []
    warnings: list[str] = []

    row_count = int(len(df))
    column_count = int(len(df.columns))
    if row_count == 0:
        errors.append("DataFrame has no rows.")
    if column_count == 0:
        errors.append("DataFrame has no columns.")
    if len(set(map(str, df.columns))) != len(df.columns):
        errors.append("DataFrame contains duplicate column names.")

    empty_columns = [str(column) for column in df.columns if df[column].isna().all()]
    constant_columns = [str(column) for column in df.columns if df[column].nunique(dropna=False) <= 1]
    if empty_columns:
        warnings.append(f"Empty columns detected: {', '.join(empty_columns)}")
    if constant_columns:
        warnings.append(f"Constant columns detected: {', '.join(constant_columns)}")

    result = ValidationResult(
        is_valid=not errors,
        row_count=row_count,
        column_count=column_count,
        errors=errors,
        warnings=warnings,
        empty_columns=empty_columns,
        constant_columns=constant_columns,
    )
    logger.info("Validation completed: valid=%s rows=%s columns=%s", result.is_valid, row_count, column_count)
    return result.to_dict()


def split_valid_rejected(
    df: pd.DataFrame,
    *,
    required_columns: list[str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split rows into valid and rejected sets using optional required columns."""
    if not required_columns:
        return df.copy(), df.iloc[0:0].copy()
    missing = [column for column in required_columns if column not in df.columns]
    if missing:
        return df.iloc[0:0].copy(), df.copy()
    rejected_mask = df[required_columns].isna().any(axis=1)
    return df.loc[~rejected_mask].copy(), df.loc[rejected_mask].copy()

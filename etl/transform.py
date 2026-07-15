"""Generic, dataset-agnostic dataframe transformations."""

from __future__ import annotations

import logging
import re
import unicodedata
from collections import Counter

import pandas as pd

logger = logging.getLogger(__name__)

MISSING_MARKERS = {"", "na", "n/a", "null", "none", "nan", "missing", "-"}


def _normalize_name(column: object) -> str:
    """Normalize one column name to a safe snake_case identifier."""
    name = str(column).strip().lower()
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"[^a-z0-9]+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")
    return name or "column"


def _deduplicate_columns(columns: list[str]) -> list[str]:
    """Suffix duplicate column names while preserving order."""
    seen: Counter[str] = Counter()
    result: list[str] = []
    for column in columns:
        seen[column] += 1
        if seen[column] == 1:
            result.append(column)
        else:
            result.append(f"{column}_{seen[column]}")
    return result


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Return a dataframe with normalized and unique column names."""
    transformed = df.copy()
    normalized = [_normalize_name(column) for column in transformed.columns]
    transformed.columns = _deduplicate_columns(normalized)
    logger.info("Normalized %s column names", len(transformed.columns))
    return transformed


def trim_string_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Trim leading and trailing whitespace from object/string columns."""
    transformed = df.copy()
    string_columns = transformed.select_dtypes(include=["object", "string"]).columns
    for column in string_columns:
        transformed[column] = transformed[column].map(lambda value: value.strip() if isinstance(value, str) else value)
    return transformed


def standardize_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Convert common textual missing markers to pandas NA."""
    transformed = df.copy()
    string_columns = transformed.select_dtypes(include=["object", "string"]).columns
    for column in string_columns:
        transformed[column] = transformed[column].map(
            lambda value: pd.NA
            if isinstance(value, str) and value.strip().lower() in MISSING_MARKERS
            else value
        )
    return transformed


def drop_empty_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Drop rows where all values are missing."""
    return df.dropna(how="all").copy()


def drop_duplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Drop fully duplicated rows."""
    return df.drop_duplicates().copy()


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Apply safe technical cleaning without business assumptions."""
    transformed = normalize_column_names(df)
    transformed = trim_string_columns(transformed)
    transformed = standardize_missing_values(transformed)
    transformed = drop_empty_rows(transformed)
    transformed = drop_duplicate_rows(transformed)
    logger.info("Cleaned dataframe from %s to %s rows", len(df), len(transformed))
    return transformed.reset_index(drop=True)

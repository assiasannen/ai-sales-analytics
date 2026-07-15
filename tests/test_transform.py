from __future__ import annotations

import pandas as pd

from etl.transform import (
    clean_dataframe,
    normalize_column_names,
    standardize_missing_values,
    trim_string_columns,
)


def test_normalize_column_names_and_duplicates() -> None:
    df = pd.DataFrame([[1, 2, 3]], columns=[" Revenue $ ", "Sales Region!", "Revenue $"])
    result = normalize_column_names(df)
    assert list(result.columns) == ["revenue", "sales_region", "revenue_2"]


def test_trim_strings() -> None:
    df = pd.DataFrame({"name": ["  A  "]})
    assert trim_string_columns(df).loc[0, "name"] == "A"


def test_standardize_missing_values() -> None:
    df = pd.DataFrame({"value": ["N/A", "ok"]})
    result = standardize_missing_values(df)
    assert result["value"].isna().iloc[0]


def test_clean_dataframe_drops_empty_and_duplicate_rows() -> None:
    df = pd.DataFrame({" A ": [" x ", " x ", None], "B": [1, 1, None]})
    result = clean_dataframe(df)
    assert result.shape == (1, 2)
    assert result.loc[0, "a"] == "x"

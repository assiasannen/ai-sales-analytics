from __future__ import annotations

import pandas as pd

from etl.validate import split_valid_rejected, validate_dataframe


def test_validate_dataframe_valid() -> None:
    result = validate_dataframe(pd.DataFrame({"a": [1], "b": [2]}))
    assert result["is_valid"] is True


def test_validate_dataframe_empty() -> None:
    result = validate_dataframe(pd.DataFrame())
    assert result["is_valid"] is False


def test_empty_and_constant_columns_detected() -> None:
    result = validate_dataframe(pd.DataFrame({"a": [None, None], "b": [1, 1]}))
    assert "a" in result["empty_columns"]
    assert "b" in result["constant_columns"]


def test_split_valid_rejected() -> None:
    df = pd.DataFrame({"a": [1, None], "b": ["x", "y"]})
    valid, rejected = split_valid_rejected(df, required_columns=["a"])
    assert len(valid) == 1
    assert len(rejected) == 1

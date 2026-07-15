from __future__ import annotations

import json

import pandas as pd

from etl.inspect import profile_dataframe, profile_to_json


def test_profile_dataframe_contains_expected_keys() -> None:
    df = pd.DataFrame({"a": [1, 1, None], "b": ["x", "x", "x"]})
    profile = profile_dataframe(df)
    assert profile["row_count"] == 3
    assert profile["column_count"] == 2
    assert profile["missing_values"]["a"] == 1
    assert "b" in profile["constant_columns"]


def test_profile_serializes_to_json() -> None:
    profile = profile_dataframe(pd.DataFrame({"a": [1]}))
    assert json.loads(profile_to_json(profile))["row_count"] == 1

from __future__ import annotations

import pandas as pd
import pytest

from etl.exceptions import DatabaseLoadError
from etl.load import load_dataframe_to_postgres, validate_sql_identifier


class FakeDataFrame(pd.DataFrame):
    called_with: dict[str, object] | None = None

    @property
    def _constructor(self):
        return FakeDataFrame

    def to_sql(self, **kwargs):
        self.called_with = kwargs


def test_validate_sql_identifier_accepts_safe_name() -> None:
    assert validate_sql_identifier("sales_raw") == "sales_raw"


def test_validate_sql_identifier_rejects_invalid_name() -> None:
    with pytest.raises(DatabaseLoadError):
        validate_sql_identifier("sales raw;drop")


def test_load_dataframe_rejects_empty() -> None:
    with pytest.raises(DatabaseLoadError):
        load_dataframe_to_postgres(pd.DataFrame(), "sales_raw", engine=object())


def test_load_dataframe_calls_to_sql() -> None:
    df = FakeDataFrame({"a": [1]})
    rows = load_dataframe_to_postgres(df, "sales_raw", engine=object())
    assert rows == 1

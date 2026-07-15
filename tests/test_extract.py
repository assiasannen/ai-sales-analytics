from __future__ import annotations

import pandas as pd
import pytest

from etl.exceptions import ExtractionError, UnsupportedFileFormatError
from etl.extract import extract_dataset, find_supported_files


def test_extract_valid_csv(tmp_path) -> None:
    path = tmp_path / "data.csv"
    path.write_text("A,B\n1,x\n2,y\n", encoding="utf-8")
    df = extract_dataset(path)
    assert df.shape == (2, 2)


def test_extract_semicolon_csv(tmp_path) -> None:
    path = tmp_path / "data.csv"
    path.write_text("A;B\n1;x\n", encoding="utf-8")
    df = extract_dataset(path)
    assert list(df.columns) == ["A", "B"]


def test_extract_tsv(tmp_path) -> None:
    path = tmp_path / "data.tsv"
    path.write_text("A\tB\n1\tx\n", encoding="utf-8")
    assert extract_dataset(path).iloc[0, 1] == "x"


def test_extract_excel(tmp_path) -> None:
    path = tmp_path / "data.xlsx"
    pd.DataFrame({"A": [1], "B": ["x"]}).to_excel(path, index=False)
    assert extract_dataset(path).shape == (1, 2)


def test_extract_json(tmp_path) -> None:
    path = tmp_path / "data.json"
    path.write_text('[{"A": 1, "B": "x"}]', encoding="utf-8")
    assert extract_dataset(path).shape == (1, 2)


def test_extract_parquet(tmp_path) -> None:
    path = tmp_path / "data.parquet"
    pd.DataFrame({"A": [1], "B": ["x"]}).to_parquet(path)
    assert extract_dataset(path).shape == (1, 2)


def test_missing_file_raises(tmp_path) -> None:
    with pytest.raises(ExtractionError):
        extract_dataset(tmp_path / "missing.csv")


def test_unsupported_extension_raises(tmp_path) -> None:
    path = tmp_path / "data.txt"
    path.write_text("hello", encoding="utf-8")
    with pytest.raises(UnsupportedFileFormatError):
        extract_dataset(path)


def test_empty_file_raises(tmp_path) -> None:
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")
    with pytest.raises(ExtractionError):
        extract_dataset(path)


def test_find_supported_files(tmp_path) -> None:
    (tmp_path / "a.csv").write_text("x\n1", encoding="utf-8")
    (tmp_path / "b.txt").write_text("x", encoding="utf-8")
    assert [path.name for path in find_supported_files(tmp_path)] == ["a.csv"]

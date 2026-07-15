from __future__ import annotations

from etl.pipeline import run_pipeline


def test_pipeline_dry_run(tmp_path) -> None:
    path = tmp_path / "data.csv"
    path.write_text("A,B\n1,x\n", encoding="utf-8")
    result = run_pipeline(path, table_name="sales_raw", dry_run=True)
    assert result.status == "dry_run"
    assert result.rows_extracted == 1
    assert result.rows_loaded == 0

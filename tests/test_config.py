from __future__ import annotations

from pathlib import Path

from etl.config import Settings, ensure_project_directories, get_project_root


def test_project_root_exists() -> None:
    assert get_project_root().name == "ai-sales-analytics"


def test_database_url_is_built_when_missing(monkeypatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    settings = Settings()
    assert "postgresql+psycopg2://" in settings.database_url


def test_ensure_project_directories(tmp_path: Path) -> None:
    settings = Settings(
        RAW_DATA_PATH=tmp_path / "raw",
        PROCESSED_DATA_PATH=tmp_path / "processed",
        REJECTED_DATA_PATH=tmp_path / "rejected",
        EXPORT_DATA_PATH=tmp_path / "exports",
        MODEL_PATH=tmp_path / "models",
        REPORT_PATH=tmp_path / "reports",
        LOG_PATH=tmp_path / "logs",
    )
    ensure_project_directories(settings)
    assert settings.raw_data_dir.exists()
    assert settings.log_dir.exists()

"""Runtime configuration for ETL and project paths."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def get_project_root() -> Path:
    """Return the absolute project root path."""
    return Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=get_project_root() / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = Field(default="AI Sales Analytics Platform", validation_alias="APP_NAME")
    app_env: str = Field(default="development", validation_alias="APP_ENV")
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")

    raw_data_path: Path = Field(default=Path("data/raw"), validation_alias="RAW_DATA_PATH")
    processed_data_path: Path = Field(
        default=Path("data/processed"), validation_alias="PROCESSED_DATA_PATH"
    )
    rejected_data_path: Path = Field(
        default=Path("data/rejected"), validation_alias="REJECTED_DATA_PATH"
    )
    export_data_path: Path = Field(default=Path("data/exports"), validation_alias="EXPORT_DATA_PATH")
    model_path: Path = Field(default=Path("models"), validation_alias="MODEL_PATH")
    report_path: Path = Field(default=Path("reports"), validation_alias="REPORT_PATH")
    log_path: Path = Field(default=Path("logs"), validation_alias="LOG_PATH")

    postgres_host: str = Field(default="localhost", validation_alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, validation_alias="POSTGRES_PORT")
    postgres_db: str = Field(default="ai_sales_analytics", validation_alias="POSTGRES_DB")
    postgres_user: str = Field(default="postgres", validation_alias="POSTGRES_USER")
    postgres_password: str = Field(default="change_me", validation_alias="POSTGRES_PASSWORD")
    database_url: str | None = Field(default=None, validation_alias="DATABASE_URL")

    @model_validator(mode="after")
    def build_database_url(self) -> Settings:
        """Build the database URL when it is not provided."""
        if not self.database_url:
            self.database_url = (
                "postgresql+psycopg2://"
                f"{self.postgres_user}:{self.postgres_password}"
                f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
            )
        return self

    def absolute_path(self, value: Path) -> Path:
        """Return an absolute path relative to the project root when needed."""
        path = Path(value)
        if path.is_absolute():
            return path
        return get_project_root() / path

    @property
    def raw_data_dir(self) -> Path:
        """Absolute raw data directory."""
        return self.absolute_path(self.raw_data_path)

    @property
    def processed_data_dir(self) -> Path:
        """Absolute processed data directory."""
        return self.absolute_path(self.processed_data_path)

    @property
    def rejected_data_dir(self) -> Path:
        """Absolute rejected data directory."""
        return self.absolute_path(self.rejected_data_path)

    @property
    def export_data_dir(self) -> Path:
        """Absolute export data directory."""
        return self.absolute_path(self.export_data_path)

    @property
    def model_dir(self) -> Path:
        """Absolute model directory."""
        return self.absolute_path(self.model_path)

    @property
    def report_dir(self) -> Path:
        """Absolute report directory."""
        return self.absolute_path(self.report_path)

    @property
    def log_dir(self) -> Path:
        """Absolute log directory."""
        return self.absolute_path(self.log_path)


def ensure_project_directories(settings: Settings | None = None) -> None:
    """Create project runtime directories if they do not exist."""
    active_settings = settings or get_settings()
    for directory in (
        active_settings.raw_data_dir,
        active_settings.processed_data_dir,
        active_settings.rejected_data_dir,
        active_settings.export_data_dir,
        active_settings.model_dir,
        active_settings.report_dir,
        active_settings.log_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return cached settings for normal runtime use."""
    settings = Settings()
    ensure_project_directories(settings)
    return settings

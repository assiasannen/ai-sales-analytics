"""Central logging configuration."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from etl.config import get_project_root

SENSITIVE_WORDS = ("password", "api_key", "secret", "token", "authorization")


class SecretRedactionFilter(logging.Filter):
    """Redact obvious secret values from log messages."""

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        lowered = message.lower()
        if any(word in lowered for word in SENSITIVE_WORDS):
            record.msg = "Sensitive configuration value redacted."
            record.args = ()
        return True


def configure_logging(log_level: str = "INFO") -> None:
    """Configure console and file logging with a uniform format."""
    level = getattr(logging, log_level.upper(), logging.INFO)
    log_dir = get_project_root() / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.handlers.clear()

    redaction_filter = SecretRedactionFilter()
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(redaction_filter)

    file_handler = RotatingFileHandler(
        Path(log_dir) / "application.log",
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    file_handler.addFilter(redaction_filter)

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

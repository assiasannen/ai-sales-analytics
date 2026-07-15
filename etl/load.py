"""Database loading helpers for PostgreSQL."""

from __future__ import annotations

import logging
import re

import pandas as pd
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from etl.config import get_settings
from etl.exceptions import DatabaseLoadError

logger = logging.getLogger(__name__)
IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_sql_identifier(identifier: str, *, label: str = "identifier") -> str:
    """Validate a SQL identifier to avoid unsafe dynamic SQL."""
    if not IDENTIFIER_PATTERN.match(identifier):
        raise DatabaseLoadError(f"Invalid SQL {label}: {identifier!r}")
    return identifier


def create_database_engine() -> Engine:
    """Create a SQLAlchemy engine from environment configuration."""
    settings = get_settings()
    if not settings.database_url:
        raise DatabaseLoadError("DATABASE_URL is required to create a database engine.")
    return create_engine(settings.database_url, pool_pre_ping=True)


def test_database_connection(engine: Engine | None = None) -> bool:
    """Return True when a simple database query succeeds."""
    active_engine = engine or create_database_engine()
    try:
        with active_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info("Database connection succeeded")
        return True
    except SQLAlchemyError as exc:
        logger.error("Database connection failed: %s", exc.__class__.__name__)
        return False


def load_dataframe_to_postgres(
    df: pd.DataFrame,
    table_name: str,
    *,
    schema: str = "raw",
    if_exists: str = "append",
    engine: Engine | None = None,
) -> int:
    """Load a dataframe into PostgreSQL using pandas to_sql."""
    if df.empty:
        raise DatabaseLoadError("Cannot load an empty dataframe.")
    validate_sql_identifier(table_name, label="table name")
    validate_sql_identifier(schema, label="schema name")
    if if_exists not in {"fail", "replace", "append"}:
        raise DatabaseLoadError("if_exists must be one of: fail, replace, append.")

    active_engine = engine or create_database_engine()
    try:
        df.to_sql(
            name=table_name,
            con=active_engine,
            schema=schema,
            if_exists=if_exists,
            index=False,
            method="multi",
            chunksize=1000,
        )
    except SQLAlchemyError as exc:
        raise DatabaseLoadError(f"Failed to load dataframe into {schema}.{table_name}") from exc
    logger.info("Loaded %s rows into %s.%s", len(df), schema, table_name)
    return int(len(df))

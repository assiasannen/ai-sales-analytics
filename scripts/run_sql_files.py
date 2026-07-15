from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import argparse

from sqlalchemy import text

from etl.load import create_database_engine


def main() -> int:
    """Run SQL files in lexical order."""
    parser = argparse.ArgumentParser(description="Run SQL files against PostgreSQL.")
    parser.add_argument("--sql-dir", default="sql")
    args = parser.parse_args()

    sql_dir = PROJECT_ROOT / args.sql_dir
    files = sorted(sql_dir.glob("*.sql"))
    engine = create_database_engine()
    with engine.begin() as connection:
        for file_path in files:
            if file_path.name == "01_create_database.sql":
                continue
            sql = file_path.read_text(encoding="utf-8")
            if sql.strip():
                print(f"Running {file_path.name}")
                connection.execute(text(sql))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

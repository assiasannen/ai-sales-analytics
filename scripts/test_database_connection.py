from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from etl.load import test_database_connection


def main() -> int:
    """Test the configured PostgreSQL connection."""
    ok = test_database_connection()
    print("Database connection OK" if ok else "Database connection failed")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

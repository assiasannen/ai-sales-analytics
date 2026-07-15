from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import argparse

from etl.pipeline import run_pipeline


def main() -> int:
    """Run the generic ETL pipeline."""
    parser = argparse.ArgumentParser(description="Run generic ETL/ELT ingestion.")
    parser.add_argument("file_path")
    parser.add_argument("--table", required=True)
    parser.add_argument("--schema", default="raw")
    parser.add_argument("--sheet-name", default=0)
    parser.add_argument("--if-exists", default="append", choices=["fail", "replace", "append"])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    result = run_pipeline(
        args.file_path,
        table_name=args.table,
        schema=args.schema,
        sheet_name=args.sheet_name,
        if_exists=args.if_exists,
        dry_run=args.dry_run,
    )
    print(result.to_json())
    return 0 if result.status in {"success", "dry_run"} else 1


if __name__ == "__main__":
    raise SystemExit(main())

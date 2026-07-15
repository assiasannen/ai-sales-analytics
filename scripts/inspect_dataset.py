from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import argparse

from etl.extract import extract_dataset
from etl.inspect import profile_dataframe, profile_to_json


def main() -> int:
    """Inspect a source dataset and print a generic profile."""
    parser = argparse.ArgumentParser(description="Inspect a dataset without business assumptions.")
    parser.add_argument("file_path")
    parser.add_argument("--sheet-name", default=0)
    args = parser.parse_args()

    path = Path(args.file_path)
    df = extract_dataset(path, sheet_name=args.sheet_name)
    profile = profile_dataframe(df)
    print(f"File: {path}")
    print(f"Size bytes: {path.stat().st_size}")
    print(f"Type: {path.suffix.lower()}")
    print(profile_to_json(profile))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import argparse


def main() -> int:
    """Placeholder for future Power BI exports after warehouse views exist."""
    parser = argparse.ArgumentParser(description="Export warehouse views for Power BI.")
    parser.parse_args()
    print("Power BI exports require configured warehouse views after dataset selection.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

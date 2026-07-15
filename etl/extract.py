"""Dataset extraction helpers with generic file support."""

from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import Final

import pandas as pd

from etl.exceptions import ExtractionError, UnsupportedFileFormatError

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS: Final[set[str]] = {".csv", ".tsv", ".xlsx", ".xls", ".json", ".parquet"}
COMMON_ENCODINGS: Final[tuple[str, ...]] = ("utf-8-sig", "utf-8", "cp1252", "latin1")


def _resolve_source(file_path: str | Path) -> Path:
    """Validate and resolve a source file path."""
    path = Path(file_path).expanduser()
    if not path.exists():
        raise ExtractionError(f"Dataset file does not exist: {path}")
    if not path.is_file():
        raise ExtractionError(f"Dataset path is not a file: {path}")
    return path


def _detect_encoding(path: Path, preferred_encoding: str | None = None) -> str:
    """Return the first encoding that can decode a small sample."""
    encodings = (preferred_encoding,) if preferred_encoding else COMMON_ENCODINGS
    sample = path.read_bytes()[:8192]
    if not sample:
        raise ExtractionError(f"Dataset file is empty: {path}")
    for encoding in encodings:
        if encoding is None:
            continue
        try:
            sample.decode(encoding)
            logger.info("Detected encoding %s for %s", encoding, path.name)
            return encoding
        except UnicodeDecodeError:
            logger.debug("Encoding %s did not decode %s", encoding, path.name)
    raise ExtractionError(f"Could not decode file with supported encodings: {path}")


def _detect_separator(path: Path, encoding: str, extension: str) -> str:
    """Detect a CSV or TSV delimiter."""
    if extension == ".tsv":
        return "	"
    sample = path.read_text(encoding=encoding, errors="strict")[:8192]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;	")
        separator = dialect.delimiter
    except csv.Error:
        separator = ","
    logger.info("Detected separator %r for %s", separator, path.name)
    return separator


def _read_delimited(path: Path, extension: str, encoding: str | None) -> pd.DataFrame:
    """Read CSV or TSV using controlled encoding and delimiter detection."""
    detected_encoding = _detect_encoding(path, encoding)
    separator = _detect_separator(path, detected_encoding, extension)
    try:
        return pd.read_csv(path, sep=separator, encoding=detected_encoding)
    except pd.errors.EmptyDataError as exc:
        raise ExtractionError(f"Dataset file is empty: {path}") from exc
    except (UnicodeDecodeError, ValueError, OSError) as exc:
        raise ExtractionError(f"Failed to read delimited dataset {path}: {exc}") from exc


def _read_excel(path: Path, sheet_name: str | int | None) -> pd.DataFrame:
    """Read an Excel workbook and return one dataframe."""
    try:
        result = pd.read_excel(path, sheet_name=sheet_name)
    except ValueError as exc:
        raise ExtractionError(f"Failed to read Excel dataset {path}: {exc}") from exc
    if isinstance(result, dict):
        if not result:
            raise ExtractionError(f"Excel workbook contains no sheets: {path}")
        first_sheet_name = next(iter(result))
        logger.info("Using first Excel sheet %s from %s", first_sheet_name, path.name)
        return result[first_sheet_name]
    return result


def extract_dataset(
    file_path: str | Path,
    *,
    sheet_name: str | int | None = 0,
    encoding: str | None = None,
) -> pd.DataFrame:
    """Extract a supported source file into a pandas DataFrame."""
    path = _resolve_source(file_path)
    extension = path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFileFormatError(
            f"Unsupported file format: {extension}. Supported formats are: "
            f"{', '.join(sorted(SUPPORTED_EXTENSIONS))}."
        )

    try:
        if extension in {".csv", ".tsv"}:
            df = _read_delimited(path, extension, encoding)
        elif extension in {".xlsx", ".xls"}:
            df = _read_excel(path, sheet_name)
        elif extension == ".json":
            df = pd.read_json(path)
        elif extension == ".parquet":
            df = pd.read_parquet(path)
        else:
            raise UnsupportedFileFormatError(f"Unsupported file format: {extension}")
    except UnsupportedFileFormatError:
        raise
    except ValueError as exc:
        raise ExtractionError(f"Failed to read dataset {path}: {exc}") from exc

    if df.empty:
        raise ExtractionError(f"Extracted dataset is empty: {path}")
    logger.info("Extracted %s rows and %s columns from %s", len(df), len(df.columns), path.name)
    return df


def find_supported_files(directory: str | Path) -> list[Path]:
    """Return supported files in a directory sorted by name."""
    path = Path(directory).expanduser()
    if not path.exists():
        raise ExtractionError(f"Directory does not exist: {path}")
    if not path.is_dir():
        raise ExtractionError(f"Path is not a directory: {path}")
    return sorted(
        file for file in path.iterdir() if file.is_file() and file.suffix.lower() in SUPPORTED_EXTENSIONS
    )

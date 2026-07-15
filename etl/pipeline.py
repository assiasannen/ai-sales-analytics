"""Generic ETL/ELT pipeline orchestration."""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from etl.config import get_settings
from etl.extract import extract_dataset
from etl.inspect import profile_dataframe, write_profile_json
from etl.load import load_dataframe_to_postgres
from etl.transform import clean_dataframe
from etl.validate import split_valid_rejected, validate_dataframe

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class PipelineResult:
    """Result metadata for one pipeline execution."""

    run_id: str
    source_file: str
    started_at: datetime
    finished_at: datetime | None
    status: str
    rows_extracted: int
    rows_transformed: int
    rows_loaded: int
    rows_rejected: int
    raw_table_name: str
    profile_path: str | None
    rejected_file_path: str | None
    report_path: str | None
    errors: list[str]
    warnings: list[str]

    def to_dict(self) -> dict[str, object]:
        """Return JSON-friendly result metadata."""
        data = asdict(self)
        data["started_at"] = self.started_at.isoformat()
        data["finished_at"] = self.finished_at.isoformat() if self.finished_at else None
        return data

    def to_json(self) -> str:
        """Serialize result metadata."""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=True)


def run_pipeline(
    file_path: str | Path,
    *,
    table_name: str,
    schema: str = "raw",
    sheet_name: str | int | None = 0,
    if_exists: str = "append",
    dry_run: bool = False,
) -> PipelineResult:
    """Run generic extraction, profiling, validation, and optional raw loading."""
    settings = get_settings()
    run_id = str(uuid4())
    started_at = datetime.now(UTC)
    source = str(Path(file_path))
    errors: list[str] = []
    warnings: list[str] = []
    profile_path: Path | None = None
    rejected_file_path: Path | None = None
    rows_loaded = 0
    rows_rejected = 0

    try:
        extracted = extract_dataset(file_path, sheet_name=sheet_name)
        profile = profile_dataframe(extracted)
        profile_path = write_profile_json(profile, settings.report_dir / f"profile_{run_id}.json")
        transformed = clean_dataframe(extracted)
        validation = validate_dataframe(transformed)
        warnings.extend(str(item) for item in validation.get("warnings", []))
        errors.extend(str(item) for item in validation.get("errors", []))
        valid_df, rejected_df = split_valid_rejected(transformed)
        rows_rejected = int(len(rejected_df))
        if rows_rejected:
            rejected_file_path = settings.rejected_data_dir / f"rejected_{run_id}.csv"
            rejected_df.to_csv(rejected_file_path, index=False)
        if validation.get("is_valid") is not True:
            status = "failed"
        elif dry_run:
            status = "dry_run"
        else:
            rows_loaded = load_dataframe_to_postgres(
                valid_df,
                table_name,
                schema=schema,
                if_exists=if_exists,
            )
            status = "success"
        rows_extracted = int(len(extracted))
        rows_transformed = int(len(transformed))
    except Exception as exc:  # noqa: BLE001 - converted to structured pipeline output.
        logger.exception("Pipeline failed for %s", source)
        errors.append(str(exc))
        status = "failed"
        rows_extracted = 0
        rows_transformed = 0

    return PipelineResult(
        run_id=run_id,
        source_file=source,
        started_at=started_at,
        finished_at=datetime.now(UTC),
        status=status,
        rows_extracted=rows_extracted,
        rows_transformed=rows_transformed,
        rows_loaded=rows_loaded,
        rows_rejected=rows_rejected,
        raw_table_name=table_name,
        profile_path=str(profile_path) if profile_path else None,
        rejected_file_path=str(rejected_file_path) if rejected_file_path else None,
        report_path=None,
        errors=errors,
        warnings=warnings,
    )

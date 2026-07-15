CREATE TABLE IF NOT EXISTS audit.etl_runs (
    run_id UUID PRIMARY KEY,
    pipeline_name VARCHAR(150) NOT NULL,
    source_file TEXT NOT NULL,
    raw_table_name VARCHAR(150),
    started_at TIMESTAMPTZ NOT NULL,
    finished_at TIMESTAMPTZ,
    status VARCHAR(30) NOT NULL,
    rows_extracted BIGINT DEFAULT 0,
    rows_transformed BIGINT DEFAULT 0,
    rows_loaded BIGINT DEFAULT 0,
    rows_rejected BIGINT DEFAULT 0,
    profile_path TEXT,
    rejected_file_path TEXT,
    report_path TEXT,
    warning_count INTEGER DEFAULT 0,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit.data_quality_results (
    check_id BIGSERIAL PRIMARY KEY,
    run_id UUID REFERENCES audit.etl_runs(run_id),
    check_name VARCHAR(150) NOT NULL,
    severity VARCHAR(30) NOT NULL,
    passed BOOLEAN NOT NULL,
    details JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

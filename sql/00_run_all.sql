-- Run these files in order with psql or scripts/run_sql_files.py.
-- 01_create_database.sql should be executed from a maintenance database if needed.
\i sql/02_create_schemas.sql
\i sql/03_create_audit_tables.sql
\i sql/04_create_raw_tables.sql
\i sql/05_create_staging_tables.sql
\i sql/06_create_dimensions.sql
\i sql/07_create_fact_tables.sql
\i sql/08_transformations.sql
\i sql/09_data_quality_checks.sql
\i sql/10_business_views.sql
\i sql/11_indexes.sql

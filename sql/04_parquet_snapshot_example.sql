-- Snapshot example. Athena CTAS requires an EMPTY destination prefix.
-- Historic snapshot was created as skill_comparison_20261128; do not overwrite it.
-- Change the timestamp and S3 prefix for each new snapshot.
CREATE TABLE skillgraph_db.sg_skill_comparison_snapshot_NEW_RUN
WITH (
    format = 'PARQUET',
    external_location = 's3://skillgraph-lsda-2026/curated/snapshots/skill_comparison_NEW_RUN/',
    write_compression = 'SNAPPY'
)
AS
SELECT skill_name, jobs_mentioning_skill, demand_pct,
       documented_courses, coverage_status, esco_uri
FROM skillgraph_db.sg_final_skill_comparison;

-- To run, replace NEW_RUN in BOTH the table name and S3 location with a unique value.

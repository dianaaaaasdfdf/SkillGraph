-- Copy into Athena and replace BOTH FINAL_YYYYMMDD_HHMM placeholders.
-- IMPORTANT: the destination S3 prefix must be empty and unique.
-- This CTAS materializes the CURRENT views into a new historical Parquet snapshot.
CREATE TABLE skillgraph_db.sg_skill_comparison_snapshot_FINAL_YYYYMMDD_HHMM
WITH (
 format='PARQUET',
 external_location='s3://skillgraph-lsda-2026/curated/snapshots/skill_comparison_FINAL_YYYYMMDD_HHMM/',
 write_compression='SNAPPY'
)
AS SELECT skill_name, jobs_mentioning_skill, demand_pct,
          documented_courses, coverage_status, esco_uri
FROM skillgraph_db.sg_final_skill_comparison;

-- Execute separately after CTAS:
-- SELECT COUNT(*) AS skill_rows FROM skillgraph_db.sg_skill_comparison_snapshot_FINAL_YYYYMMDD_HHMM;

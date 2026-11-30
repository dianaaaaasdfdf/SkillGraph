-- Verified successful in AWS Athena on 2026-11-29: 37 total skill rows, 35 job-observed skills, 115 candidates.
-- Earlier CTAS (without _v2) failed: unsupported timezone-aware timestamp in Parquet; do not rerun v2 at an occupied location.
-- SkillGraph: preserve the current 115-job skill comparison as a physical Parquet dataset.
-- Prerequisite: no new live ingestions/extractions after the validated 115-job query.
-- IMPORTANT: external_location must be EMPTY and never reused by a previous CTAS.
-- If this suffix exists, change BOTH table name and S3 prefix to a new identifier.
CREATE TABLE skillgraph_db.sg_skill_comparison_snapshot_20261129_final_v2
WITH (
    format = 'PARQUET',
    external_location = 's3://skillgraph-lsda-2026/curated/snapshots/skill_comparison_20261129_final_v2/',
    write_compression = 'SNAPPY'
)
AS
WITH population AS (
    SELECT COUNT(DISTINCT job_id) AS analyzed_jobs
    FROM skillgraph_db.sg_analytics
    WHERE candidate_flag = true
)
SELECT
    DATE '2026-11-29' AS cohort_reference_date,
    to_iso8601(current_timestamp AT TIME ZONE 'UTC') AS snapshot_created_utc,
    p.analyzed_jobs,
    s.skill_name,
    s.jobs_mentioning_skill,
    s.demand_pct,
    s.documented_courses,
    s.coverage_status,
    s.esco_uri
FROM skillgraph_db.sg_final_skill_comparison s
CROSS JOIN population p;

-- Run separately after successful creation:
-- SELECT COUNT(*) AS skill_rows,
--        COUNT_IF(jobs_mentioning_skill > 0) AS skills_observed_in_jobs
-- FROM skillgraph_db.sg_skill_comparison_snapshot_20261129_final_v2;
-- Anticipated observed skill types: 35; total skill_rows may include course-only skills.
-- Also check SELECT DISTINCT analyzed_jobs (expected 115) from snapshot.

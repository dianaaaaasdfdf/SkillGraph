-- SkillGraph: reproducible stratified sample of job-skill mentions.
-- Cohort: finalized 115 candidate jobs (2026-11-29); do not rerun ingestion first.
-- Review grain: one distinct (job_id, skill_name) link, not one job.
-- Three strata, 10 links each, chosen with a stable hash for reproducibility.
-- Execute this SELECT alone in Athena and download the resulting 30-row CSV.
WITH eligible AS (
    SELECT DISTINCT job_id
    FROM skillgraph_db.sg_analytics
    WHERE candidate_flag = true
),
labelled AS (
    SELECT
        j.job_id,
        j.title,
        j.location,
        j.skill_name,
        j.matched_text,
        j.evidence_snippet,
        j.mapping_status,
        CASE
            WHEN j.skill_name IN (
                'Apache Spark', 'Git', 'Snowflake', 'Docker',
                'Data Engineering', 'Data Pipelines', 'Data Modeling',
                'Time Series Forecasting', 'Machine Learning',
                'REST APIs', 'Data Visualization', 'ETL or ELT',
                'Deep Learning', 'Natural Language Processing'
            ) THEN 'AMBIGUOUS_OR_BROAD'
            WHEN j.skill_name IN (
                'Python', 'SQL', 'AWS', 'Azure', 'Databricks',
                'dbt', 'Airflow', 'Power BI', 'Tableau'
            ) THEN 'COMMON_TECHNOLOGIES'
            ELSE 'OTHER_SPECIALIZED_TECHNOLOGIES'
        END AS review_stratum
    FROM skillgraph_db.sg_js_latest j
    JOIN eligible e ON j.job_id = e.job_id
),
ranked AS (
    SELECT
        labelled.*,
        ROW_NUMBER() OVER (
            PARTITION BY review_stratum
            ORDER BY to_hex(
                md5(to_utf8(CAST(job_id AS varchar) || '|' || skill_name))
            ), job_id, skill_name
        ) AS sample_rank
    FROM labelled
)
SELECT
    '2026-11-29' AS cohort_date,
    review_stratum,
    sample_rank,
    job_id,
    title,
    location,
    skill_name,
    matched_text,
    evidence_snippet,
    mapping_status
FROM ranked
WHERE sample_rank <= 10
ORDER BY review_stratum, sample_rank

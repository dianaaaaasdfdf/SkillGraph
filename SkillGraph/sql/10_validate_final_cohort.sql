-- SkillGraph: reconcile the current Athena candidate population with curated job-skill rows.
-- One read-only statement. In the expected outcome, orphan_or_non_candidate_links = 0
-- and duplicate_job_skill_rows = 0. Do not assume this without running the query.
WITH candidates AS (
    SELECT DISTINCT job_id
    FROM skillgraph_db.sg_analytics
    WHERE candidate_flag = true
),
job_skill_pairs AS (
    SELECT job_id, skill_name, COUNT(*) AS row_count
    FROM skillgraph_db.sg_js_latest
    GROUP BY job_id, skill_name
),
quality AS (
    SELECT
        COALESCE(SUM(
            CASE WHEN c.job_id IS NULL THEN p.row_count ELSE 0 END
        ), 0) AS orphan_or_non_candidate_links,
        COALESCE(SUM(p.row_count - 1), 0) AS duplicate_job_skill_rows,
        COUNT(DISTINCT CASE WHEN c.job_id IS NOT NULL THEN p.job_id END)
            AS eligible_jobs_with_detected_skills
    FROM job_skill_pairs p
    LEFT JOIN candidates c ON p.job_id = c.job_id
),
population AS (
    SELECT COUNT(*) AS candidate_jobs FROM candidates
)
SELECT
    population.candidate_jobs,
    quality.eligible_jobs_with_detected_skills,
    quality.orphan_or_non_candidate_links,
    quality.duplicate_job_skill_rows
FROM population
CROSS JOIN quality;

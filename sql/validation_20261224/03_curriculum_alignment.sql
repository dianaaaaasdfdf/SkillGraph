-- executed on 24 December 2026 
-- <BATCH> represents one complete pipeline run
WITH job_skills AS (
    SELECT DISTINCT kind, item_id, skill
    FROM skillgraph_db.sg_pilot_v4
    WHERE batch = '<BATCH>'
      AND kind IN ('job', 'secondary_job')
),
course_skills AS (
    SELECT DISTINCT skill
    FROM skillgraph_db.sg_pilot_v4
    WHERE batch = '<BATCH>'
      AND kind = 'course'
)
SELECT
    j.kind AS source,
    COUNT(*) AS total_skill_links,
    COUNT(c.skill) AS documented_links,
    COUNT(*) - COUNT(c.skill) AS unmatched_links,
    ROUND(100.0 * COUNT(c.skill) / COUNT(*), 2)
        AS curriculum_coverage_pct,
    ROUND(100.0 * (COUNT(*) - COUNT(c.skill))
        / COUNT(*), 2) AS review_pct
FROM job_skills j
LEFT JOIN course_skills c
    ON j.skill = c.skill
GROUP BY j.kind;

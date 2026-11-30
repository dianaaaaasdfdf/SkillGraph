-- Review jobs with zero detected skills for potential missed technologies.
-- The final cohort has 3 such jobs; these are not part of the 30 positive links.
-- The excerpt is limited to 600 characters for easier inspection.
WITH candidates AS (
    SELECT job_id, title, location, description
    FROM skillgraph_db.sg_analytics
    WHERE candidate_flag = true
),
matched AS (
    SELECT DISTINCT job_id FROM skillgraph_db.sg_js_latest
)
SELECT
    c.job_id,
    c.title,
    c.location,
    substr(
        regexp_replace(coalesce(c.description, ''), '<[^>]*>', ' '),
        1, 600
    ) AS description_excerpt
FROM candidates c
LEFT JOIN matched m ON c.job_id = m.job_id
WHERE m.job_id IS NULL
ORDER BY c.job_id

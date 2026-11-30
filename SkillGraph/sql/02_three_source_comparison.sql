-- SkillGraph: job -> skill -> documented course evidence integration.
-- Query previously executed successfully in Athena in the project.
-- Use the latest Glue table names after validating each crawler.
CREATE OR REPLACE VIEW skillgraph_db.sg_final_skill_comparison AS
WITH job_demand AS (
    SELECT skill_name,
           COUNT(DISTINCT job_id) AS jobs_mentioning_skill,
           MAX(esco_uri) AS esco_uri
    FROM skillgraph_db.sg_js_latest
    GROUP BY skill_name
),
course_coverage AS (
    SELECT skill_name,
           COUNT(DISTINCT course_id) AS documented_courses,
           COUNT(*) AS evidence_links,
           SUM(CASE WHEN course_evidence_type = 'DIRECT_TOPIC' THEN 1 ELSE 0 END)
               AS direct_evidence_links,
           MAX(esco_uri) AS esco_uri
    FROM skillgraph_db.sg_cs_latest
    GROUP BY skill_name
),
total_jobs AS (
    SELECT COUNT(DISTINCT job_id) AS analyzed_jobs
    FROM skillgraph_db.sg_analytics
    WHERE candidate_flag = true
)
SELECT COALESCE(j.skill_name, c.skill_name) AS skill_name,
       COALESCE(j.jobs_mentioning_skill, 0) AS jobs_mentioning_skill,
       ROUND(100.0 * COALESCE(j.jobs_mentioning_skill, 0)
              / NULLIF(t.analyzed_jobs, 0), 1) AS demand_pct,
       COALESCE(c.documented_courses, 0) AS documented_courses,
       COALESCE(c.evidence_links, 0) AS evidence_links,
       CASE WHEN c.skill_name IS NULL THEN 'NEEDS_CURRICULUM_REVIEW'
            WHEN c.direct_evidence_links > 0 THEN 'DIRECT_EVIDENCE'
            ELSE 'RELATED_EVIDENCE' END AS coverage_status,
       COALESCE(j.esco_uri, c.esco_uri) AS esco_uri
FROM job_demand j
FULL OUTER JOIN course_coverage c ON j.skill_name = c.skill_name
CROSS JOIN total_jobs t;

-- Then run as a separate Athena statement:
-- SELECT * FROM skillgraph_db.sg_final_skill_comparison
-- ORDER BY jobs_mentioning_skill DESC;

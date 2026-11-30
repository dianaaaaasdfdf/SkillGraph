-- Run after BOTH latest Lambda steps complete. Confirms the same candidate
-- population underlies the current analytical tables.
WITH population AS (
 SELECT COUNT(DISTINCT job_id) AS candidate_jobs
 FROM skillgraph_db.sg_analytics WHERE candidate_flag = true
), extracted AS (
 SELECT COUNT(*) AS job_skill_links, COUNT(DISTINCT job_id) AS jobs_with_skills,
        COUNT(DISTINCT skill_name) AS skills_detected
 FROM skillgraph_db.sg_js_latest
), courses AS (
 SELECT COUNT(*) AS course_skill_links, COUNT(DISTINCT course_id) AS courses_matched,
        COUNT(DISTINCT skill_name) AS distinct_course_skills
 FROM skillgraph_db.sg_cs_latest
)
SELECT * FROM population CROSS JOIN extracted CROSS JOIN courses;

-- Optional check: every job-skill link refers to a current candidate job.
-- Run as a separate statement:
-- SELECT COUNT(*) AS orphan_links FROM skillgraph_db.sg_js_latest j
-- LEFT JOIN skillgraph_db.sg_analytics a ON j.job_id = a.job_id
-- WHERE a.job_id IS NULL OR a.candidate_flag IS DISTINCT FROM true;

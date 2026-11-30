-- SkillGraph: Source table validations. Run each statement separately in Athena.
-- Verified reference inputs: 9 courses, 71 topic rows and 13,939 ESCO concepts.
-- Job and curated counts will change with live updates.
SELECT COUNT(*) AS courses, COUNT(DISTINCT course_id) AS distinct_courses
FROM skillgraph_db.sg_catalog;

SELECT COUNT(*) AS evidence_rows, COUNT(DISTINCT course_id) AS courses_with_evidence
FROM skillgraph_db.sg_skill_evidence;

SELECT COUNT(*) AS esco_rows, COUNT(DISTINCT concepturi) AS distinct_concepts
FROM skillgraph_db.sg_reference;

SELECT COUNT(*) AS all_jobs, COUNT(DISTINCT job_id) AS unique_jobs,
       COUNT_IF(candidate_flag = true) AS candidate_jobs
FROM skillgraph_db.sg_analytics;

SELECT COUNT(*) AS job_skill_links, COUNT(DISTINCT job_id) AS matched_jobs,
       COUNT(DISTINCT skill_name) AS skill_names
FROM skillgraph_db.sg_js_latest;

SELECT COUNT(*) AS course_evidence_links,
       COUNT(DISTINCT course_id) AS matched_courses,
       COUNT(DISTINCT skill_name) AS matched_skill_names
FROM skillgraph_db.sg_cs_latest;

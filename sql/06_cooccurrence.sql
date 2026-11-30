-- Jaccard similarity for the 15 investigated technology review priorities.
WITH selected AS (
 SELECT DISTINCT j.job_id, j.skill_name
 FROM skillgraph_db.sg_js_latest j
 JOIN skillgraph_db.sg_review_priorities r ON j.skill_name = r.skill_name
 WHERE r.skill_category = 'SPECIFIC_TECHNOLOGY'
   AND r.coverage_status = 'NEEDS_CURRICULUM_REVIEW'
), counts AS (
 SELECT skill_name, COUNT(DISTINCT job_id) AS jobs_with_skill
 FROM selected GROUP BY skill_name
), pairs AS (
 SELECT a.skill_name AS skill_1, b.skill_name AS skill_2,
        COUNT(DISTINCT a.job_id) AS jobs_with_both
 FROM selected a
 JOIN selected b ON a.job_id = b.job_id AND a.skill_name < b.skill_name
 GROUP BY a.skill_name, b.skill_name
)
SELECT p.skill_1, p.skill_2, p.jobs_with_both,
       (a.jobs_with_skill + b.jobs_with_skill - p.jobs_with_both)
         AS jobs_with_either,
       ROUND(100.0 * p.jobs_with_both /
             NULLIF(a.jobs_with_skill + b.jobs_with_skill - p.jobs_with_both,0), 1)
         AS jaccard_pct
FROM pairs p
JOIN counts a ON a.skill_name = p.skill_1
JOIN counts b ON b.skill_name = p.skill_2
ORDER BY p.jobs_with_both DESC, jaccard_pct DESC
LIMIT 15;

-- Run each SELECT separately in Athena after both CTAS tables have been created.
-- Verified for skill snapshot: 37 rows, 35 observed job-skill types, 115 candidates. Optimizer snapshot not yet run; expected 10 scenarios, 5 budgets, 2 objectives.
SELECT
    COUNT(*) AS skill_rows,
    COUNT_IF(jobs_mentioning_skill > 0) AS skills_observed_in_jobs,
    MIN(analyzed_jobs) AS candidate_jobs
FROM skillgraph_db.sg_skill_comparison_snapshot_20261129_final_v2;

SELECT
    COUNT(*) AS scenario_rows,
    COUNT(DISTINCT budget_hours) AS budgets,
    COUNT(DISTINCT objective) AS objectives
FROM skillgraph_db.sg_optimization_snapshot_20261129_final;

SELECT budget_hours, objective, selected_modules, hours_used,
       links_targeted, jobs_reached
FROM skillgraph_db.sg_optimization_snapshot_20261129_final
WHERE budget_hours = 12
ORDER BY objective;
-- Expected: MAX_JOBS 186 links/73 jobs, MAX_LINKS 199 links/67 jobs.

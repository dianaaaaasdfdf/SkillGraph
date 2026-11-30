-- Execute each SELECT in its own Athena query tab. Do not select the whole file.
-- 1. Frozen skill comparison
SELECT
    COUNT(*) AS total_skill_rows,
    COUNT_IF(jobs_mentioning_skill > 0) AS observed_skills,
    MIN(analyzed_jobs) AS analyzed_jobs
FROM skillgraph_db.sg_skill_comparison_snapshot_20261129_final_v2

-- 2. Frozen optimization (run in a separate query tab)
-- SELECT
--     COUNT(*) AS scenario_rows,
--     COUNT(DISTINCT budget_hours) AS budgets,
--     COUNT(DISTINCT objective) AS objectives
-- FROM skillgraph_db.sg_optimization_snapshot_20261129_final

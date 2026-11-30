SELECT
    COUNT(*) AS scenario_rows,
    COUNT(DISTINCT budget_hours) AS budgets,
    COUNT(DISTINCT objective) AS objectives
FROM skillgraph_db.sg_optimization_snapshot_20261129_final

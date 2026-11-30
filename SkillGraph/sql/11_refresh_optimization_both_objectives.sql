-- SkillGraph: 29 November 2026 current cohort budget sensitivity
-- Two objectives in one query, 5 budgets x 2 objectives = 10 rows.
-- Uses LIVE sg_js_latest, sg_review_priorities, and 6 pre-defined sg_module_options.
-- Does not change AWS data. Run after successful extraction and Athena reconciliation.
WITH modules AS (
    SELECT DISTINCT module_id, module_name, hours, module_bit
    FROM skillgraph_db.sg_module_options
),
combinations AS (
    SELECT CAST(x AS BIGINT) AS combo_id
    FROM UNNEST(SEQUENCE(1, 63)) AS t(x)
),
chosen AS (
    SELECT c.combo_id, m.module_id, m.module_name, m.hours
    FROM combinations c CROSS JOIN modules m
    WHERE bitwise_and(c.combo_id, CAST(m.module_bit AS BIGINT)) > 0
),
combo_info AS (
    SELECT combo_id, SUM(hours) AS hours_used,
           array_join(array_agg(module_name ORDER BY module_id), ' + ') AS selected_modules
    FROM chosen GROUP BY combo_id
),
target_skills AS (
    SELECT DISTINCT j.job_id, j.skill_name
    FROM skillgraph_db.sg_js_latest j
    JOIN skillgraph_db.sg_review_priorities r ON j.skill_name = r.skill_name
    WHERE r.skill_category = 'SPECIFIC_TECHNOLOGY'
      AND r.coverage_status = 'NEEDS_CURRICULUM_REVIEW'
),
covered AS (
    SELECT DISTINCT c.combo_id, j.job_id, j.skill_name
    FROM chosen c
    JOIN skillgraph_db.sg_module_options m ON m.module_id = c.module_id
    JOIN target_skills j ON j.skill_name = m.skill_name
),
scores AS (
    SELECT i.combo_id, i.selected_modules, i.hours_used,
           COUNT(c.job_id) AS links_targeted,
           COUNT(DISTINCT c.job_id) AS jobs_reached
    FROM combo_info i LEFT JOIN covered c ON i.combo_id = c.combo_id
    GROUP BY i.combo_id, i.selected_modules, i.hours_used
),
budgets AS (
    SELECT budget_hours FROM (VALUES (8), (10), (12), (14), (16)) AS t(budget_hours)
),
objectives AS (
    SELECT objective FROM (VALUES ('MAX_LINKS'), ('MAX_JOBS')) AS t(objective)
),
ranked AS (
    SELECT b.budget_hours, o.objective,
           s.combo_id, s.selected_modules, s.hours_used,
           s.links_targeted, s.jobs_reached,
           ROW_NUMBER() OVER (
             PARTITION BY b.budget_hours, o.objective
             ORDER BY
               CASE WHEN o.objective = 'MAX_LINKS' THEN s.links_targeted
                    ELSE s.jobs_reached END DESC,
               CASE WHEN o.objective = 'MAX_LINKS' THEN s.jobs_reached
                    ELSE s.links_targeted END DESC,
               s.hours_used ASC, s.combo_id ASC
           ) AS rank_no
    FROM budgets b
    CROSS JOIN objectives o
    CROSS JOIN scores s
    WHERE s.hours_used <= b.budget_hours
)
SELECT budget_hours, objective, selected_modules,
       hours_used, links_targeted, jobs_reached
FROM ranked
WHERE rank_no = 1
ORDER BY budget_hours, objective;

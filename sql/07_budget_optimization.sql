-- Requires sg_module_options (from sql/03_optimization_12h.sql)
-- and sg_review_priorities (from sql/05_review_priorities.sql).
-- Evaluates all 63 nonempty workshop combinations for budgets 8, 10, 12, 14, 16.
-- Change the ORDER BY inside ranked to maximize jobs_reached instead of links_targeted.
WITH modules AS (
 SELECT DISTINCT module_id, module_name, hours, module_bit
 FROM skillgraph_db.sg_module_options
), combinations AS (
 SELECT CAST(x AS BIGINT) AS combo_id FROM UNNEST(SEQUENCE(1,63)) AS t(x)
), chosen AS (
 SELECT c.combo_id, m.module_id, m.module_name, m.hours
 FROM combinations c CROSS JOIN modules m
 WHERE bitwise_and(c.combo_id, CAST(m.module_bit AS BIGINT)) > 0
), combo_info AS (
 SELECT combo_id, SUM(hours) AS hours_used,
        array_join(array_agg(module_name ORDER BY module_id),' + ') AS selected_modules
 FROM chosen GROUP BY combo_id
), target_skills AS (
 SELECT DISTINCT j.job_id, j.skill_name
 FROM skillgraph_db.sg_js_latest j
 JOIN skillgraph_db.sg_review_priorities p ON j.skill_name = p.skill_name
 WHERE p.skill_category = 'SPECIFIC_TECHNOLOGY'
   AND p.coverage_status = 'NEEDS_CURRICULUM_REVIEW'
), covered AS (
 SELECT DISTINCT c.combo_id, j.job_id, j.skill_name
 FROM chosen c JOIN skillgraph_db.sg_module_options m ON c.module_id = m.module_id
 JOIN target_skills j ON j.skill_name = m.skill_name
), scores AS (
 SELECT i.combo_id, i.selected_modules, i.hours_used,
        COUNT(c.job_id) AS links_targeted,
        COUNT(DISTINCT c.job_id) AS jobs_reached
 FROM combo_info i LEFT JOIN covered c ON i.combo_id = c.combo_id
 GROUP BY i.combo_id, i.selected_modules, i.hours_used
), budgets AS (
 SELECT budget_hours FROM (VALUES (8),(10),(12),(14),(16)) AS t(budget_hours)
), ranked AS (
 SELECT b.budget_hours, s.*, ROW_NUMBER() OVER (
  PARTITION BY b.budget_hours
  ORDER BY s.links_targeted DESC, s.jobs_reached DESC,
           s.hours_used ASC, s.combo_id
 ) AS rank_no
 FROM budgets b JOIN scores s ON s.hours_used <= b.budget_hours
)
SELECT budget_hours, selected_modules, hours_used, links_targeted, jobs_reached
FROM ranked WHERE rank_no = 1 ORDER BY budget_hours;

-- ALTERNATIVE OBJECTIVE, separate execution:
-- Replace ORDER BY inside ROW_NUMBER above with:
-- ORDER BY s.jobs_reached DESC, s.links_targeted DESC,
--          s.hours_used ASC, s.combo_id

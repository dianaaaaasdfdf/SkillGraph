-- Module options and exact 12-hour optimization, from the tested project model.
-- Run CREATE VIEW first; then run the following WITH... SELECT separately in Athena.
CREATE OR REPLACE VIEW skillgraph_db.sg_module_options AS
SELECT module_id, module_name, hours, module_bit, skill_name
FROM (
    VALUES
    ('M1', 'Lakehouse Engineering', 5, 1, 'Databricks'),
    ('M1', 'Lakehouse Engineering', 5, 1, 'Apache Spark'),
    ('M1', 'Lakehouse Engineering', 5, 1, 'Azure'),
    ('M2', 'Analytics Engineering', 4, 2, 'dbt'),
    ('M2', 'Analytics Engineering', 4, 2, 'Git'),
    ('M2', 'Analytics Engineering', 4, 2, 'Airflow'),
    ('M3', 'Platform Engineering', 3, 4, 'Docker'),
    ('M3', 'Platform Engineering', 3, 4, 'Kubernetes'),
    ('M3', 'Platform Engineering', 3, 4, 'Terraform'),
    ('M4', 'Cloud Data Warehouses', 3, 8, 'Snowflake'),
    ('M4', 'Cloud Data Warehouses', 3, 8, 'BigQuery'),
    ('M4', 'Cloud Data Warehouses', 3, 8, 'Google Cloud'),
    ('M5', 'ML Development Tools', 4, 16, 'PyTorch'),
    ('M5', 'ML Development Tools', 4, 16, 'Docker'),
    ('M5', 'ML Development Tools', 4, 16, 'Git'),
    ('M6', 'Streaming Technologies', 3, 32, 'Kafka'),
    ('M6', 'Streaming Technologies', 3, 32, 'Scala'),
    ('M6', 'Streaming Technologies', 3, 32, 'Apache Spark')
) AS t (module_id, module_name, hours, module_bit, skill_name);

-- BEGIN SECOND STATEMENT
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
feasible AS (
    SELECT combo_id, SUM(hours) AS hours_used,
           array_join(array_agg(module_name ORDER BY module_id), ' + ') AS selected_modules
    FROM chosen GROUP BY combo_id HAVING SUM(hours) <= 12
),
review_job_skills AS (
    SELECT DISTINCT j.job_id, j.skill_name
    FROM skillgraph_db.sg_js_latest j
    JOIN skillgraph_db.sg_review_priorities p ON j.skill_name = p.skill_name
    WHERE p.skill_category = 'SPECIFIC_TECHNOLOGY'
      AND p.coverage_status = 'NEEDS_CURRICULUM_REVIEW'
),
covered AS (
    SELECT DISTINCT f.combo_id, j.job_id, j.skill_name
    FROM feasible f
    JOIN chosen c ON f.combo_id = c.combo_id
    JOIN skillgraph_db.sg_module_options m ON c.module_id = m.module_id
    JOIN review_job_skills j ON j.skill_name = m.skill_name
)
SELECT f.selected_modules, f.hours_used,
       COUNT(c.job_id) AS job_skill_links_addressed,
       COUNT(DISTINCT c.job_id) AS jobs_with_at_least_one_target_skill,
       COUNT(DISTINCT c.skill_name) AS distinct_skills_addressed
FROM feasible f LEFT JOIN covered c ON f.combo_id = c.combo_id
GROUP BY f.combo_id, f.selected_modules, f.hours_used
ORDER BY job_skill_links_addressed DESC,
         jobs_with_at_least_one_target_skill DESC,
         hours_used ASC
LIMIT 10;

-- Executed manually in Athena on 24 December 2026 after the scheduled multisource run.
-- Replace <BATCH> with the saved batch ID; the 54 and 300 denominators apply to this snapshot only.
WITH modules (id, workshop, hours, skills) AS (
    VALUES
    (1, 'Lakehouse Engineering', 5,
        ARRAY['Databricks','Apache Spark','Azure']),
    (2, 'Analytics Engineering', 4,
        ARRAY['dbt','Git','Airflow']),
    (3, 'Platform Engineering', 3,
        ARRAY['Docker','Kubernetes','Terraform']),
    (4, 'Cloud Data Warehouses', 3,
        ARRAY['Snowflake','BigQuery','Google Cloud']),
    (5, 'ML Development Tools', 4,
        ARRAY['PyTorch','Docker','Git']),
    (6, 'Streaming Technologies', 3,
        ARRAY['Kafka','Scala','Apache Spark'])
),
portfolios AS (
    SELECT workshop AS portfolio,
           hours, skills, 1 AS workshop_count
    FROM modules

    UNION ALL

    SELECT CONCAT(a.workshop, ' + ', b.workshop),
           a.hours + b.hours,
           ARRAY_DISTINCT(CONCAT(a.skills, b.skills)),
           2
    FROM modules a
    JOIN modules b ON a.id < b.id
),
portfolio_skills AS (
    SELECT portfolio, hours, workshop_count, skill
    FROM portfolios
    CROSS JOIN UNNEST(skills) AS t(skill)
    WHERE hours <= 12
),
course_skills AS (
    SELECT DISTINCT skill
    FROM skillgraph_db.sg_pilot_v4
    WHERE batch = '<BATCH>'
      AND kind = 'course'
),
unmatched AS (
    SELECT DISTINCT j.kind, j.item_id, j.skill
    FROM skillgraph_db.sg_pilot_v4 j
    LEFT JOIN course_skills c ON j.skill = c.skill
    WHERE j.batch = '<BATCH>'
      AND j.kind IN ('job','secondary_job')
      AND c.skill IS NULL
),
scores AS (
    SELECT
        u.kind AS source,
        p.portfolio,
        p.hours,
        p.workshop_count,
        COUNT(*) AS addressed_skill_links,
        COUNT(DISTINCT u.item_id) AS ads_addressed
    FROM unmatched u
    JOIN portfolio_skills p ON u.skill = p.skill
    GROUP BY u.kind, p.portfolio,
             p.hours, p.workshop_count
),
ranked AS (
    SELECT *,
        ROUND(
            100.0 * ads_addressed /
            CASE WHEN source = 'job' THEN 54 ELSE 300 END,
            2
        ) AS reach_pct,
        MAX(
            CASE WHEN workshop_count = 1
                 THEN ads_addressed ELSE 0 END
        ) OVER (PARTITION BY source) AS best_single,
        ROW_NUMBER() OVER (
            PARTITION BY source
            ORDER BY ads_addressed DESC,
                     addressed_skill_links DESC,
                     hours, portfolio
        ) AS portfolio_rank
    FROM scores
)
SELECT *,
       ads_addressed - best_single AS net_gain
FROM ranked
WHERE portfolio_rank <= 5
ORDER BY source, portfolio_rank;

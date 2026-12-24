-- Executed manually in Athena on 24 December 2026 after the scheduled multisource run.
-- Replace <BATCH> with the saved batch ID; the 54 and 300 denominators apply to this snapshot only.
WITH course_skills AS (
    SELECT DISTINCT skill
    FROM skillgraph_db.sg_pilot_v4
    WHERE batch = '<BATCH>'
      AND kind = 'course'
),
skill_gaps AS (
    SELECT
        j.skill,
        COUNT(DISTINCT CASE
            WHEN j.kind = 'job' THEN j.item_id
        END) AS arbeitnow_ads,
        COUNT(DISTINCT CASE
            WHEN j.kind = 'secondary_job' THEN j.item_id
        END) AS eurojobs_ads
    FROM skillgraph_db.sg_pilot_v4 j
    LEFT JOIN course_skills c
        ON j.skill = c.skill
    WHERE j.batch = '<BATCH>'
      AND j.kind IN ('job', 'secondary_job')
      AND c.skill IS NULL
    GROUP BY j.skill
)
SELECT
    skill,
    arbeitnow_ads,
    ROUND(100.0 * arbeitnow_ads / 54, 2)
        AS arbeitnow_demand_pct,
    eurojobs_ads,
    ROUND(100.0 * eurojobs_ads / 300, 2)
        AS eurojobs_demand_pct,
    CASE
        WHEN arbeitnow_ads > 0 AND eurojobs_ads > 0
            THEN 'Both sources'
        ELSE 'Single source'
    END AS demand_evidence
FROM skill_gaps
ORDER BY eurojobs_ads DESC, arbeitnow_ads DESC
LIMIT 15;

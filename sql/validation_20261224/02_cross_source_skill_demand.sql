-- Executed manually in Athena on 24 December 2026 after the scheduled multisource run.
-- Replace <BATCH> with the saved batch ID; the 54 and 300 denominators apply to this snapshot only.
WITH demand AS (
    SELECT
        skill,
        COUNT(DISTINCT CASE
            WHEN kind = 'job' THEN item_id
        END) AS arbeitnow_ads,
        COUNT(DISTINCT CASE
            WHEN kind = 'secondary_job' THEN item_id
        END) AS eurojobs_ads
    FROM skillgraph_db.sg_pilot_v4
    WHERE batch = '<BATCH>'
      AND kind IN ('job', 'secondary_job')
    GROUP BY skill
)
SELECT
    skill,
    arbeitnow_ads,
    ROUND(100.0 * arbeitnow_ads / 54, 2)
        AS arbeitnow_demand_pct,
    eurojobs_ads,
    ROUND(100.0 * eurojobs_ads / 300, 2)
        AS eurojobs_demand_pct
FROM demand
ORDER BY eurojobs_ads DESC, arbeitnow_ads DESC
LIMIT 15;

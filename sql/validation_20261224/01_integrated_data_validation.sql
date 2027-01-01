-- executed on 24 December 2026 
-- <BATCH> represents one complete pipeline run
SELECT
    kind,
    COUNT(*) AS skill_links,
    COUNT(DISTINCT item_id) AS distinct_items,
    COUNT(DISTINCT skill) AS distinct_skills
FROM skillgraph_db.sg_pilot_v4
WHERE batch = '<BATCH>'
GROUP BY kind
ORDER BY kind;

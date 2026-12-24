-- Executed manually in Athena on 24 December 2026 after the scheduled multisource run.
-- Replace <BATCH> with the saved batch ID; the 54 and 300 denominators apply to this snapshot only.
SELECT
    kind,
    COUNT(*) AS skill_links,
    COUNT(DISTINCT item_id) AS distinct_items,
    COUNT(DISTINCT skill) AS distinct_skills
FROM skillgraph_db.sg_pilot_v4
WHERE batch = '<BATCH>'
GROUP BY kind
ORDER BY kind;

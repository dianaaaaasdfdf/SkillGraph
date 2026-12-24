-- Optional verification for all canonical links, not technology-specific coverage.
WITH f AS (
    SELECT DISTINCT kind,item_id,skill
    FROM sg_pilot_v4 WHERE batch='<BATCH>'
), c AS (SELECT DISTINCT skill FROM f WHERE kind='course')
SELECT f.kind,COUNT(*) AS total_links,
       SUM(CASE WHEN c.skill IS NOT NULL THEN 1 ELSE 0 END) AS documented_links,
       ROUND(100.0*SUM(CASE WHEN c.skill IS NOT NULL THEN 1 ELSE 0 END)/COUNT(*),2) AS all_skill_coverage_pct
FROM f LEFT JOIN c ON f.skill=c.skill
WHERE f.kind IN ('job','secondary_job')
GROUP BY f.kind;

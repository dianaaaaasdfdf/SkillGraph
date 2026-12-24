-- Optional inspection query, NOT the executed Python ranking routine.
-- Counts distinct ads per skill. Divide by original candidate count from report (54 or 300),
-- NOT the number of ads that happen to have a fact row.
SELECT kind, skill, COUNT(DISTINCT item_id) AS adverts
FROM sg_pilot_v4
WHERE batch='<BATCH>' AND kind IN ('job','secondary_job')
GROUP BY kind,skill
ORDER BY kind,adverts DESC,skill;

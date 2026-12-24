-- Actual integration SQL; Lambda substitutes BATCH from its AWS request ID.
-- Execute twice: use 'job' and then 'secondary_job' (separate provider cohorts).
WITH j AS (
    SELECT item_id, skill FROM sg_pilot_v4 WHERE batch='<BATCH>' AND kind='job'
), c AS (
    SELECT DISTINCT skill FROM sg_pilot_v4 WHERE batch='<BATCH>' AND kind='course'
)
SELECT j.item_id,j.skill
FROM j LEFT JOIN c ON j.skill=c.skill
WHERE c.skill IS NULL;

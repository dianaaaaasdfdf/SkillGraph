-- Executed manually in Athena on 24 December 2026 after the scheduled multisource run.
-- Replace <BATCH> with the saved batch ID; the 54 and 300 denominators apply to this snapshot only.
WITH facts AS (
    SELECT DISTINCT kind, item_id, skill
    FROM skillgraph_db.sg_pilot_v4
    WHERE batch = '<BATCH>'
      AND kind IN ('job', 'secondary_job')
),
skill_counts AS (
    SELECT kind, skill, COUNT(*) AS ads
    FROM facts
    GROUP BY kind, skill
),
pairs AS (
    SELECT
        a.kind,
        a.skill AS skill_a,
        b.skill AS skill_b,
        COUNT(*) AS ads_together
    FROM facts a
    JOIN facts b
        ON a.kind = b.kind
        AND a.item_id = b.item_id
        AND a.skill < b.skill
    GROUP BY a.kind, a.skill, b.skill
),
ranked AS (
    SELECT
        p.kind AS source,
        p.skill_a,
        p.skill_b,
        p.ads_together,
        ROUND(
            100.0 * p.ads_together /
            (a.ads + b.ads - p.ads_together), 2
        ) AS jaccard_pct,
        ROW_NUMBER() OVER (
            PARTITION BY p.kind
            ORDER BY p.ads_together DESC,
                     p.skill_a, p.skill_b
        ) AS pair_rank
    FROM pairs p
    JOIN skill_counts a
        ON p.kind = a.kind AND p.skill_a = a.skill
    JOIN skill_counts b
        ON p.kind = b.kind AND p.skill_b = b.skill
)
SELECT *
FROM ranked
WHERE pair_rank <= 10
ORDER BY source, pair_rank;

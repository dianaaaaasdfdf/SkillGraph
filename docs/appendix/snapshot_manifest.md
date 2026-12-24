# Snapshot freeze and reproducibility

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../../results/README.md).


## Why snapshots are required

`sg_analytics`, `sg_js_latest` and `sg_cs_latest` are updated by the live AWS pipeline. Athena views read current sources, so an unversioned result can change between query runs. The assessment evidence therefore includes physical Parquet snapshots, a recorded analysis date and validation queries.

## Skill comparison: saved and verified

- **Athena table:** `skillgraph_db.sg_skill_comparison_snapshot_20261129_final_v2`
- **S3 location:** `s3://skillgraph-lsda-2026/curated/snapshots/skill_comparison_20261129_final_v2/`
- **Format:** Snappy Parquet
- **Observed verification:** 37 skill rows; 35 job-observed skills; denominator of 115 preliminary job candidates.
- **Why `_v2` exists:** the first CTAS failed due to an unsupported timezone-aware timestamp. Version 2 writes `snapshot_created_utc` as an ISO-8601 UTC string. The failed destination should not be reused without inspecting residual data.

## Optimization: saved and verified

- **Athena table:** `skillgraph_db.sg_optimization_snapshot_20261129_final`
- **S3 prefix:** `s3://skillgraph-lsda-2026/curated/snapshots/optimization_20261129_final/`
- **Format:** Snappy Parquet, created with an Athena CTAS query.
- **Observed verification:** **10 scenario rows**, **5 distinct budgets** (8, 10, 12, 14, 16 hours), **2 objectives** (`MAX_LINKS`, `MAX_JOBS`).
- **Primary 12h recommendation:** M1 + M2 + M4, 199 distinct job–skill links targeted and 67 jobs reached.
- **Alternative 12h recommendation:** M1 + M4 + M5, 186 links and 73 jobs.
- **SQL:** `sql/13_snapshot_optimization_115jobs.sql` contains one executable CTAS statement; `sql/15_verify_optimization_snapshot.sql` is the separate validation query.

Both final analytical snapshots are now saved. The Athena query execution IDs and exact UTC creation timestamps must still be exported; the supplied validation totals establish table contents but do not supply those metadata.

## Freeze procedure

1. Keep the EventBridge Scheduler **disabled** until workflow-level overlap and unattended permissions are fully verified.
2. Do not run live ingestion between compiling the final ranking and optimization exports.
3. Verify the Parquet snapshot counts in Athena.
4. Export snapshot query results and relevant Lambda/Step Functions evidence.
5. Commit sanitized code, SQL, result CSVs, manifests and architecture diagram to GitHub; never include credentials.

**Interpretation:** a candidate is selected by a preliminary title-based rule, and the observed skill count measures keyword detection, not skill-extraction accuracy. Zero syllabus links means no match in the reviewed evidence, not proof of absence from instruction. Workshop hours are illustrative assumptions.

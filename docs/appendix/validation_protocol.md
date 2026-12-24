# 16 — Final AWS validation and evidence-freeze protocol

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../05_quality.md).


**Purpose:** finish one coherent, traceable analytical run. This checklist is designed for the last AWS Academy lab session and should be completed before replacing historical results in the README or creating the final GitHub repository.

## A. Environment and deployment

1. Start AWS Academy Learner Lab and open the AWS console in `us-east-1`.
2. Confirm these resources exist: Lambda `skillgraph-pipeline` and `skillgraph-skill-extractor`; Step Functions `skillgraph-workflow`; S3 `skillgraph-lsda-2026`; Glue database `skillgraph_db`; CloudWatch alarm `skillgraph-workflow-failed`.
3. Confirm `skillgraph-daily-pipeline` is **Disabled**. Do **not** enable it merely to prove the schedule was created.
4. Verify `skillgraph-pipeline` includes the replay dry-run code and `LIVE_LOCK_KEY`. Confirm the configured runtime, timeout and memory. Preserve ZIP exports of the current deployed code.

## B. Final live workflow execution — completed on 29 November at screenshot level

In Step Functions → State machines → `skillgraph-workflow` → **Start execution**, paste:

```json
{"ingestion_event":{"mode":"live"}}
```

Both `IngestJobs` and `ExtractSkills` **were shown as Succeeded in the 29 November screenshot**. The Step Functions **execution ARN**, precise UTC timestamps, and both Task output payloads still need to be recorded. The current definition uses Lambda service integration; an **uncaught Python exception** causes the task to fail. Always inspect Lambda application payloads too: a service-level successful invocation alone does not prove that an application's result is logically successful.

**Ingestion checks:**
- `Payload.statusCode` is `200`; parse `Payload.body` and confirm `mode="live"`, `status="success"`, `persisted_live_outputs=true`.
- Confirm the run report at the returned `run_id` in `runs/` and the saved batch at `raw_key`.
- Lambda logs show `LIVE INGESTION LOCK ACQUIRED` and `LIVE INGESTION LOCK RELEASED`.
- If the task fails, inspect error history before retrying. **Do not manually delete the lock unless you first verify that no ingestion is running.**

**Extraction checks:**
- `Payload.status="success"`; record the extraction `run_id`, `candidate_jobs`, `jobs_with_skills`, `job_skill_links`, `course_skill_evidence_links`.
- Confirm the report at `quality/skill_extraction/latest/report.json` and the two curated JSONL files.

> Important: A standalone replay invocation of `skillgraph-pipeline` does not refresh production files. The replay task itself remains a dry-run; the *next extractor task* in Step Functions would still read the current production analytical JSONL, not the replay batch.

## C. Athena reconciliation: execute after a successful workflow

Use `sql/01_source_validation.sql` for the reference tables. Then run:

```sql
WITH population AS (
  SELECT COUNT(DISTINCT job_id) AS candidate_jobs
  FROM skillgraph_db.sg_analytics
  WHERE candidate_flag = true
), extracted AS (
  SELECT COUNT(*) AS job_skill_links,
         COUNT(DISTINCT job_id) AS jobs_with_skills,
         COUNT(DISTINCT skill_name) AS detected_skill_types
  FROM skillgraph_db.sg_js_latest
), courses AS (
  SELECT COUNT(*) AS course_evidence_links,
         COUNT(DISTINCT course_id) AS matched_courses,
         COUNT(DISTINCT skill_name) AS matched_skill_types
  FROM skillgraph_db.sg_cs_latest
)
SELECT * FROM population CROSS JOIN extracted CROSS JOIN courses;
```

Check that candidate count and extractor report agree. The updated 29 November Athena count is **115 candidates**, **680 job–skill links**, **112 jobs with skills**, **35 distinct observed skill names**, **18 course-skill links**, and **7 courses**. The earlier 110-candidate ingestion and 106-job analytical cohort were older data cuts. Do not reuse 106 as a denominator for refreshed skill counts.

**Preserve the actual response** under `results/final_run/` using filenames with the execution date. Record the Athena query execution IDs and UTC timestamps.

## D. Freeze one coherent analytical cohort — ranking and optimization completed

1. Refresh the view using `sql/02_three_source_comparison.sql` (the view automatically reflects current source rows).
2. The current skill-demand ranking is recorded in `results/skill_demand_ranking_115jobs_20261129.csv`. Both optimization objectives across five budgets have been rerun using `sql/11_refresh_optimization_both_objectives.sql`; the 10 resulting rows are recorded in `results/optimization_both_objectives_115jobs_20261129.csv`. Co-occurrence figures in the main report remain from the historic 106-job cohort unless recomputed.
3. **Skill-comparison snapshot complete:** `sg_skill_comparison_snapshot_20261129_final_v2` returned 37 total skill rows, 35 job-observed skills and 115 candidates. Do **not** rerun its CTAS at the same S3 destination. **Next**, execute `sql/13_snapshot_optimization_115jobs.sql` into its new empty prefix and verify 10 scenarios, 5 budgets and 2 objectives.
4. Record the new snapshot table, S3 location, row count, Athena query ID and any relevant cost indicators.

## E. What to export for the final repository

- Source ZIP or `.py` for each deployed Lambda; verify the downloaded code matches the version that was tested.
- Step Functions → state machine **actual** definition (ASL JSON), not just the repo's reference template; and one successful execution screenshot + input/output.
- EventBridge Scheduler configuration: target/input, timezone and **Disabled** state (unless later enabled and tested).
- Glue crawler configurations, Athena table names and key SQL scripts; query-results CSV files.
- S3 run reports, extraction-quality reports, final snapshot prefix and row count; S3 screenshot showing raw/clean/curated layout.
- CloudWatch failure alarm screen. An alarm without a notification action does **not** email failures.
- ESCO release information, course source manifest, course evidence counts and any manual validation examples.

## F. Final go/no-go conditions

A **documented prototype** can be submitted even if the daily EventBridge schedule remains disabled. Describe it as *configured, not operating unattended*. Do not call the system a fully validated production scheduler until Scheduler target-role permission, failure recovery and operational monitoring are actually tested.

Leave source inputs and the historic snapshot unchanged during documentation. Never commit AWS access credentials, full private S3 exports or unlicensed source documents.


**29 November update:** Athena checks reported 112 valid candidate job IDs with skills and zero invalid/duplicate links. The full 35-skill ranking is stored in `results/skill_demand_ranking_115jobs_20261129.csv`, and both objectives were evaluated across all five budgets (10 scenarios) in `results/optimization_both_objectives_115jobs_20261129.csv`. Only the dated Parquet freeze and final AWS evidence exports remain for this phase.

# Final execution evidence

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../08_operations.md).


## Executive summary

The **deployed Standard Step Functions workflow** completed a live, two-Lambda run on 29 November 2026 with both `IngestJobs` and `ExtractSkills` succeeding. The ingestion Lambda stored a final master containing **3,026 jobs** and identified **115 preliminary data-role candidates**. The extractor returned **680 distinct job–skill relationships for 112 candidate jobs** and **18 course–skill evidence links**. These outputs agree with subsequent Athena reconciliation for the 115-job cohort: no job–skill orphans or duplicate pairs were reported.

The evidence in this page is based on the **project author's exported Step Functions execution JSON and screenshots**, not a direct download from their AWS account. Public evidence files omit AWS account identifiers, Lambda request IDs, and unrelated HTTP headers.

## Workflow evidence and timing

| Item | Value |
|---|---|
| Workflow | `skillgraph-workflow` (Standard), AWS `us-east-1` |
| Status | `SUCCEEDED` |
| Execution time | 29 Nov 2026, **14:47:19.160–14:47:31.894 UTC** |
| Duration | **12.734 seconds** |
| State transitions shown in execution details | **4** |
| Invocation input | `{"ingestion_event":{"mode":"live"}}` |
| IngestJobs business status | `statusCode: 200` and JSON `status: success` |
| ExtractSkills business status | JSON `status: success` |

The service-integration results show successful AWS Lambda invocations and successful *application-level* results in **this execution**. The deployed state machine still lacks a general business-status Choice guard, so other future returned error payloads would require specific handling.

## Ingestion stage — API → raw/clean S3

| Recorded metric | Value |
|---|---:|
| Downloaded advertisements | **1,464** |
| Unique advertisements in batch | **1,464** |
| Invalid records | **0** |
| New job IDs | **150** |
| Jobs with changed fingerprint | **665** |
| Unchanged jobs | **649** |
| Total distinct jobs retained in master | **3,026** |
| Preliminary title-filtered candidate jobs | **115** |
| Live outputs persisted | **true** |

Verification: `150 + 665 + 649 = 1,464`. An **updated** record means the stored fingerprint changed, **not necessarily** that an employer materially revised the required skills. This source is a page-limited API sample, not the full European labour market.

- Ingestion run ID: `20261129T144720007190Z`
- Raw S3 snapshot: `raw/jobs/batch_20261129T144720007190Z.json`
- Evidence: [`step_functions_ingestion_payload_20261129.json`](../../results/final_run/step_functions_ingestion_payload_20261129.json)

## Extraction stage — analytical candidates → curated job/course skills

| Recorded metric | Value |
|---|---:|
| Candidate jobs processed | **115** |
| Jobs with ≥1 detected skill | **112** |
| Jobs without a detected dictionary skill | **3** |
| Detection coverage | **97.4%** (`112 / 115 × 100`) |
| Job–skill relationships | **680** |
| Course–skill evidence links | **18** |
| Observed skill types (Athena verification) | **35** |
| Implemented detection rules | **37** |
| Invalid candidate-to-job-skill links (Athena) | **0** |
| Duplicate `(job_id, skill_name)` pairs (Athena) | **0** |

- Extractor run ID: `20261129T144729192584Z`
- Extractor's mutable latest quality report: `quality/skill_extraction/latest/report.json`
- Evidence: [`step_functions_extraction_payload_20261129.json`](../../results/final_run/step_functions_extraction_payload_20261129.json)

**Interpretation caution:** Detection coverage is the percentage of preliminary candidate jobs containing at least one matched phrase. It is **not precision, recall, or evidence that all 680 links are mandatory employer requirements**. The 18 evidence links are matched course-skill relationships from a reviewed 71-row syllabus-evidence dataset, not 18 individual courses.

## Frozen analytical outputs

Two **manual Athena CTAS** statements saved the 115-job cohort in Parquet after the successful execution. These snapshots are fixed even when `latest` S3 files change:

| Table | Validation |
|---|---|
| `sg_skill_comparison_snapshot_20261129_final_v2` | 37 rows; 35 job-observed skills; candidate denominator 115 |
| `sg_optimization_snapshot_20261129_final` | 10 scenarios; 5 teaching-hour budgets; 2 objectives |

The 12-hour illustrative `MAX_LINKS` plan selected Lakehouse Engineering + Analytics Engineering + Cloud Data Warehouses, targeting **199 distinct job–skill relationships across 67 jobs**. `MAX_JOBS` targeted **186 relationships across 73 jobs** with a different combination. These are **demand-coverage objectives**, not measured learning impact.

## Remaining operational limitations

- The live ingestion S3 lock was previously observed being acquired and released, but a simultaneous two-writer collision was **not tested**.
- The S3 lock covers **live ingestion**, not the full two-stage workflow; the extractor writes mutable `latest` files.
- The daily EventBridge schedule was configured but remained **disabled** at the time of documentation.
- The failure alarm has no email notification action.
- The submitted evidence does not yet include query-execution IDs for the two CTAS statements, measured bucket bytes, detailed Glue crawler runtime or a labelled skill-precision audit.
- Both Parquet snapshots were created manually; the deployed Step Functions workflow does **not** automatically refresh Athena snapshots.

See [`workflow_execution_summary_20261129.json`](../../results/final_run/workflow_execution_summary_20261129.json) for the full recorded run metadata, and [15 — Run evidence](run_evidence.md) for the earlier test history.

## Measured Lambda resource usage

CloudWatch `REPORT` entries from this execution record **8,928 ms billed** and **453 MB maximum memory** for `skillgraph-pipeline`, and **3,099 ms billed** and **324 MB maximum memory** for `skillgraph-skill-extractor`; both were configured at 1,024 MB. These are the inputs to the [measured cost model](../09_costs.md) and the [sanitized performance record](../../results/final_run/lambda_billing_measurements_20261129.json).

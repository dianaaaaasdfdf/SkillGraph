# 10 — Reproducibility and testing guide

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](04_implementation.md).


This guide describes how another student could reproduce the **logic** in a compatible AWS account. It is not a one-click deployment script: the current course project was configured interactively in AWS Academy Learner Lab, and the deployed Step Functions definition has now been reviewed and included in a redacted form; exact crawler configurations and execution outputs still need to be exported.

## Prerequisites

- AWS account or AWS Academy Learner Lab with permission to use Lambda, S3, Glue, Athena and Step Functions.
- Region `us-east-1`.
- Python 3.12 Lambda runtime and Boto3 SDK support.
- Public Arbeitnow API access.
- Official ESCO skills export and verified Corvinus source documents.
- IAM role authorized for required services. The original lab used an existing role named `LabRole`; **do not assume that role exists outside AWS Academy**.

## A. Prepare the S3 data lake

1. Create an S3 bucket with a unique name (the project used `skillgraph-lsda-2026`).
2. Create or upload the prepared ESCO reference JSONL to `clean/esco/reference/SkillGraph_esco_reference.jsonl`.
3. Upload the reviewed course catalog and topic-evidence JSONL to `clean/courses/catalog/` and `clean/courses/skill_evidence/`.
4. Retain original source manifests, record source versions, and verify their record counts.
5. If using a different bucket name, update the ingestion code's `BUCKET` constant and set extractor environment variable `SKILLGRAPH_BUCKET`.

The ESCO CSV conversion script is [`src/reference_prep/SkillGraph_prepare_esco.py`](../src/reference_prep/SkillGraph_prepare_esco.py), and both the input CSV and prepared ESCO JSONL are included under [`data/esco/`](../data/esco). Its import manifest records 13,960 source rows and 13,939 distinct concept URIs. The course evidence source contains 71 rows and nine catalog courses. Confirm values in Athena after crawler execution.

## B. Deploy ingestion Lambda

- Function name: `skillgraph-pipeline`.
- Runtime: Python 3.12; memory: 1,024 MB; original lab role: `LabRole`.
- Code: [`src/ingestion/lambda_function.py`](../src/ingestion/lambda_function.py).
- Configure a suitable timeout and S3 permissions; the original live call took roughly 8–9 seconds, but network latency varies.

**Test replay without altering production:**

```json
{"mode":"replay","raw_key":"raw/jobs/batch_20261124_193006_415632.json"}
```

The example above requires that historical raw key to exist; otherwise replace it with a valid raw key for your account. Verify successful status, `persisted_live_outputs=false`, and the absence of changed production object timestamps.

**Test live:**

```json
{"mode":"live"}
```

Verify a raw batch object, master output, analytical JSONL, run report, and lock-acquired/lock-released logs. Do **not** start several live invocations at once unless deliberately testing lock behavior with appropriate safeguards.

## C. Deploy extraction Lambda

- Function name: `skillgraph-skill-extractor`.
- Runtime: Python 3.12; memory: 1,024 MB; original lab role: `LabRole`.
- Code: [`src/extraction/lambda_function.py`](../src/extraction/lambda_function.py).
- Test event: `{}`.

Verify `curated/job_skills/latest/job_skill_matches.jsonl`, `curated/course_skills/latest/course_skill_matches.jsonl`, and `quality/skill_extraction/latest/report.json`. Expected report fields include `candidate_jobs`, `jobs_with_skills`, `job_skill_links`, `course_skill_evidence_links`, `skill_rules` and run ID.

## D. Configure AWS Glue and Athena

Create database `skillgraph_db`. Set Athena query-results location to `s3://<BUCKET>/athena-results/` and use the appropriate AWS IAM permissions.

Create crawlers for these **separate** folders so they do not mix unrelated JSON objects:

| Dataset | S3 crawler source | Observed table |
|---|---|---|
| Catalog | `clean/courses/catalog/` | `sg_catalog` |
| Topic evidence | `clean/courses/skill_evidence/` | `sg_skill_evidence` |
| ESCO | `clean/esco/reference/` | `sg_reference` |
| Jobs | `clean/jobs/analytics/` | `sg_analytics` |
| Job–skill links | `curated/job_skills/latest/` | `sg_js_latest` |
| Course–skill links | `curated/course_skills/latest/` | `sg_cs_latest` |

The exact Glue-generated table names depend on the folder and table prefix, so confirm them in Glue before copying the SQL views.

## E. Validation queries

Run:

```sql
SELECT COUNT(*) AS courses FROM skillgraph_db.sg_catalog;
SELECT COUNT(*) AS topic_evidence FROM skillgraph_db.sg_skill_evidence;
SELECT COUNT(DISTINCT concepturi) AS esco_skills FROM skillgraph_db.sg_reference;
SELECT COUNT(*), COUNT(DISTINCT job_id) FROM skillgraph_db.sg_analytics;
SELECT COUNT(*), COUNT(DISTINCT job_id) FROM skillgraph_db.sg_js_latest;
SELECT COUNT(*), COUNT(DISTINCT course_id) FROM skillgraph_db.sg_cs_latest;
```

Expected values for the reference inputs: 9 courses, 71 topic rows, 13,939 ESCO concept URIs and 18 course–skill evidence links. **Job counts will change after live ingestion**. The original 106-job extraction report produced 103 jobs with detected skills and 642 links before the final rule correction.

## F. Analytical views and snapshot

Create the tested views from the project SQL scripts; include `sg_final_skill_comparison` and `sg_review_priorities`. The repo contains validation and optimization examples under [`sql/`](../sql). Re-run calculations using a consistent cohort and record the output's run IDs. Use Athena CTAS to save a **new versioned Parquet prefix**; don't overwrite the historic `skill_comparison_20261128` snapshot.

A comparison result can be validated by checking denominator, count of distinct skills and interpretation of `DIRECT_EVIDENCE`, `RELATED_EVIDENCE` and `NEEDS_CURRICULUM_REVIEW`.

## G. Orchestrate and monitor

Use the documented deployed two-step Step Functions configuration in [`workflows/state_machine_deployed_REDACTED.asl.json`](../workflows/state_machine_deployed_REDACTED.asl.json), replacing the example AWS account ID and verifying permissions. It passes an `ingestion_event` to the first task. Start execution manually with:

```json
{"ingestion_event":{"mode":"live"}}
```

After verifying the current patched functions, the state-machine output and failure path, configure EventBridge Scheduler if suitable. The original schedule `skillgraph-daily-pipeline` was created but disabled. Monitor Lambda and Step Functions logs; optionally configure a CloudWatch alarm for `ExecutionsFailed`.

## H. What an examiner should be able to inspect

- Raw API batch with a timestamp, and corresponding run report.
- Two source scripts and example invocation inputs.
- S3 folders for clean and curated outputs.
- Glue table schemas and Athena queries that calculate the counts.
- ESCO URI mapping and nonmapped technology tags.
- Course evidence with source references and inclusion flags.
- A dated KPI snapshot and optimization result table.
- Step Functions execution history and monitoring settings.
- A transparent cost-estimation sheet and data-quality limitations.

## I. Reproducibility boundaries

The exact API data is time-dependent, and the original bucket is not publicly available. To reproduce the **same historic results**, investigators need the preserved raw batch and relevant versioned reference files, not only a new live API call. Do not commit access keys, personally identifying details or copyrighted source materials without the right to share them.


## Reusing this repository without AWS Academy

1. Clone the repo; verify the 9 course catalog entries, 71 topic-evidence rows and 13,939 ESCO concepts in `data/`.
2. Change the hardcoded `BUCKET` in the ingestion Lambda and supply the extractor `SKILLGRAPH_BUCKET` environment variable.
3. Create the S3 bucket and upload the course and ESCO JSONL files to the documented prefixes.
4. Grant your own Lambda/Step Functions role minimal permissions to read/write the required prefixes and invoke the two functions. The Learner Lab `LabRole` is **not portable**.
5. Deploy the two Python 3.12 Lambda handlers; configure appropriate timeouts and memory, then test **live** followed by **dry-run replay**.
6. Create six Glue tables with the documented crawler paths and prefixes, then run SQL views in this order: `02_three_source_comparison.sql`, `05_review_priorities.sql`, the first **CREATE VIEW statement** of `03_optimization_12h.sql`, then `11_refresh_optimization_both_objectives.sql`. Athena accepts **one SQL statement per execution**.
7. Run the cohort-integrity SQL before saving outputs; snapshots use **unique empty S3 prefixes**.
8. Import the anonymized state machine definition after replacing the example account ID; keep scheduling disabled until workflow-level errors and concurrency are tested.

**Reproducibility boundary:** This repository contains reference inputs, code, SQL and recorded outputs; it does not redistribute the complete Arbeitnow job feed or all licensed/third-party PDF syllabi. A new API run will generally produce different counts. For exact historical results, consult the frozen 29 November summaries and the documented S3 snapshot metadata.

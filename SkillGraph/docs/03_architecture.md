# 03 — AWS architecture and data flow

## 3.1 Design overview

SkillGraph uses a serverless architecture in AWS `us-east-1`, built within AWS Academy Learner Lab. This was suitable because the main workload consists of short API collection runs, small reference datasets and interactive SQL analysis. The design separates **collection**, **transformation**, **cataloging** and **analysis**, so each part can be tested independently.

![SkillGraph AWS architecture](../architecture/skillgraph_architecture.png)

The primary diagram is deliberately simplified into one left-to-right data flow. Its [editable Mermaid equivalent](../architecture/skillgraph_architecture.mmd) is included, along with a [more detailed earlier diagram](../architecture/skillgraph_architecture_original_detailed.png) and [detailed Mermaid source](../architecture/skillgraph_architecture_detailed.mmd). The simplified view does **not** imply that Glue crawlers or Athena snapshot creation are orchestrated automatically; those steps were run on demand.

## 3.2 End-to-end data flow

**Stage 1 — Collect job data.** An on-demand Step Functions execution sends a `live` or `replay` instruction to `skillgraph-pipeline`. In live mode, this Lambda fetches at most five pages from Arbeitnow and saves the source responses to S3 `raw/jobs/`. Its incremental merge updates the job master and exports newline-delimited JSON for analysis. In replay mode, it reads a saved batch and performs a dry-run comparison without overwriting the live master.

**Stage 2 — Extract skills.** The second Lambda, `skillgraph-skill-extractor`, reads the analytical jobs JSONL, ESCO reference and verified syllabus-evidence JSONL. It applies **37 transparent, rule-based skill patterns**, stores at most one match per rule per job, includes the triggering text and evidence snippet, and produces the job–skill and course–skill datasets under `curated/`.

**Stage 3 — Catalog and analyze.** AWS Glue crawlers register the source and curated datasets in the Glue Data Catalog. Athena views calculate employer demand, course evidence, co-occurrence and workshop optimization. The Glue crawlers and Athena analysis are **not tasks inside the deployed Step Functions workflow**; they were run on demand for the project.

**Stage 4 — Preserve results.** Two Athena `CREATE TABLE AS SELECT` (CTAS) queries wrote the final 29 November analysis to Parquet in S3. These are dated, physical snapshots that remain unchanged when a new Lambda execution updates the `latest` files.

## 3.3 Services and justification

| Service | Role in SkillGraph | Design reason |
|---|---|---|
| AWS Lambda (`skillgraph-pipeline`) | Ingest API batches, deduplicate and maintain master | Short, repeatable Python task with no permanent server |
| AWS Lambda (`skillgraph-skill-extractor`) | Detect and normalize skill mentions | Isolates transformation logic for independent testing |
| Amazon S3 | Store raw, cleaned, curated, evidence and Parquet datasets | Durable data-lake layout with clear processing stages |
| AWS Glue crawlers / Data Catalog | Discover schemas and register S3 data | Enables Athena to query multiple JSONL sources |
| Amazon Athena | Join, validate, aggregate and optimize | SQL-on-S3 analysis without a database server |
| AWS Step Functions Standard | Invoke ingestion, then extraction | Explicit order and inspectable execution history |
| EventBridge Scheduler | Configured daily trigger | Operational option, **disabled** at the evidence cutoff |
| CloudWatch | Lambda logs, workflow metrics, failure alarm | Records runs and supports failure detection |

## 3.4 Main S3 storage layers

```text
s3://skillgraph-lsda-2026/
├── raw/jobs/batch_<RUN_ID>.json
├── clean/jobs/jobs_master.json
├── clean/jobs/job_candidates_latest.json
├── clean/jobs/analytics/jobs.jsonl
├── clean/esco/reference/SkillGraph_esco_reference.jsonl
├── clean/courses/catalog/SkillGraph_courses_v2_verified.jsonl
├── clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl
├── curated/job_skills/latest/job_skill_matches.jsonl
├── curated/course_skills/latest/course_skill_matches.jsonl
├── curated/snapshots/skill_comparison_20261129_final_v2/
├── curated/snapshots/optimization_20261129_final/
├── quality/skill_extraction/latest/report.json
├── runs/
├── locks/skillgraph_ingestion_live.lock   # only present while a live run holds the lock
└── athena-results/
```

The bucket had **143 objects and 175,361,034 bytes** at the recorded CloudShell inventory check. This is a point-in-time footprint, not a forecast of storage growth.

## 3.5 Data model and Athena tables

The pipeline works with different levels of detail:

| Dataset | Record grain | Key or deduplication |
|---|---|---|
| Jobs master / `sg_analytics` | One stored advertisement | Arbeitnow source identifier |
| ESCO / `sg_reference` | One skill concept | `conceptUri` |
| Course catalog / `sg_catalog` | One university course | `course_id` |
| Syllabus evidence / `sg_skill_evidence` | One documented course-topic statement | Source-specific evidence row |
| Job skill matches / `sg_js_latest` | One matched skill rule per job | `(job_id, skill_name)` |
| Course skill matches / `sg_cs_latest` | One eligible topic-to-rule relationship | Evidence row and skill |

The analytical views `sg_final_skill_comparison` and `sg_review_priorities` bring demand and course evidence together using reviewed rule names and ESCO URIs where valid. Missing course evidence is kept visible as `NEEDS_CURRICULUM_REVIEW`, **not** labeled a confirmed educational gap.

Our final physical Athena tables are:

- `skillgraph_db.sg_skill_comparison_snapshot_20261129_final_v2`: **37 skill rows**, of which **35 appeared in the 115-job sample**.
- `skillgraph_db.sg_optimization_snapshot_20261129_final`: **10 scenarios**, covering **5 budgets × 2 objectives**.

These were manually created after the successful 29 November workflow execution. They are not continuously refreshed by Step Functions.

## 3.6 Orchestration, monitoring and limitations

The deployed state machine `skillgraph-workflow` contains two tasks, `IngestJobs` followed by `ExtractSkills`. A live run uses:

```json
{"ingestion_event":{"mode":"live"}}
```

Both tasks succeeded on **29 November 2026** in an end-to-end execution lasting approximately **12.7 seconds**. Ingestion produced **3,026 stored jobs** and **115 preliminary candidates**; extraction produced **680 distinct job–skill links** across **112 candidate jobs**, plus **18 course-evidence links**. Evidence and detailed timestamps are in [the final run report](appendix/final_execution.md).

The ingestion Lambda uses an S3 conditional-create lock to block overlapping **live ingestion** writers. We observed the lock being acquired and released in a normal AWS test. However, simultaneous collision handling was not stress-tested, and this lock does **not** serialize the entire two-stage workflow. The current Step Functions definition also lacks an explicit check for an application-level error returned as a normal Lambda payload. The configured EventBridge schedule therefore remained **disabled**. The CloudWatch `ExecutionsFailed` alarm was created without email notifications.

These limits are part of the deployed implementation and are documented rather than described as completed production-grade automation.

# 3. Pipeline architecture and data model

## Deployed design

```mermaid
flowchart LR
   A[Arbeitnow JSON] --> L[Lambda Python 3.12]
   B[EuroJobs.ai JSON] --> L
   C[Public course pages] --> L
   D[S3 curriculum and ESCO] --> L
   S[EventBridge Scheduler] --> W[Step Functions Standard]
   W --> L
   W --> M[CloudWatch alarms]
   L --> R[S3 raw and reference snapshots]
   L --> F[S3 batch facts]
   F --> G[Glue Data Catalog]
   G --> Q[Athena SQL]
   Q --> L
   L --> H[S3 HTML and JSON results]
```

The workflow name and Lambda function are `skillgraph-pilot-v4`, in us-east-1. The State Machine is Standard and consists of one actual Task, `RunPilot`, with timeout 615s. Lambda has 1,024 MB memory and 600s timeout. All stages in the code are sequential inside the Task, not separate Lambda functions. The API snapshots, course parsing, SQL reconciliation and results are managed by that Lambda. The event carries the scheduler name, scheduled timestamp and execution ID. Existing earlier pipeline resources are left intact; the old daily schedule was disabled.

Why this architecture? S3 is cheap, durable and can preserve separate observed versions; Lambda eliminates a permanent server; Step Functions provides a workflow execution history and a failure state; Athena uses SQL over data in S3 without provisioning a database server; the Glue Data Catalog provides table schema metadata; EventBridge produces repeatable scheduled triggers; CloudWatch monitors workflow failure/timeout. Using these services reduces manual analyst intervention but does not make the implementation infinitely scalable.

## Logical flow and data contracts

1. Trigger and write immutable start manifest.
2. Collect raw JSON pages; save primary API responses.
3. Validate/deduplicate primary job records and mark candidates.
4. Read and hash curated course evidence and ESCO reference; store per-run snapshots.
5. Check public syllabus sources; if unavailable, parse registered private course documents and screen review inbox. Verify approvals by document hash.
6. Extract primary canonical ad-skill and course-skill matches. Collect and normalize EuroJobs, map provider tags separately.
7. Save a unified JSONL fact shape partitioned by AWS Lambda request ID (batch); execute the Athena SQL join once per board and compare unmatched pairs with independent Python sets.
8. Calculate KPIs, co-occurrence, segments, observed snapshot change and workshop optimization; generate HTML and JSON.
9. Write success manifest only after dashboard generation. On exception write failure manifest and re-raise; earlier run keys stay unchanged.

## Logical model

| Entity | Grain | Key | Representative fields |
|---|---|---|---|
| Primary normalized job | One source ad | `arbeitnow:<slug>` | title, description, company, location, candidate flag |
| Secondary normalized job | One source ad | `eurojobs:<id>` | title, company, country, seniority, candidate flag |
| Job-skill | One distinct ad-canonical skill | job_id + skill_name | source field, ESCO URI if mapped, mapping status |
| Course evidence | One curated course topic/evidence row | course_id + skill phrase + source | include_for_coverage, location, evidence type |
| Course-skill | One recognized course-skill association (may have multiple evidence rows) | course_id + skill_name | evidence metadata, rule mapping |
| Athena integrated fact | One job/course skill association | batch + kind + item_id + skill | kind=job, secondary_job or course |
| Run / dashboard | One invocation | batch | timestamps, quality counts, sources, KPIs, optimizer, status |

Partition projection is enabled with injected batch value; no crawler is necessary for the new table. The DDL registers one external table in Glue Data Catalog, `skillgraph_db.sg_pilot_v4`. SQL filters all CTEs by the same batch, extracts job links, LEFT JOINs to DISTINCT documented course skills, and selects unmatched links. A distinct course skill list prevents a course appearing twice from multiplying the ad-skill count. Source kinds stay separate.

## S3 storage

Existing bucket: `skillgraph-lsda-2026`. The current release uses an isolated prefix:

```text
clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl
clean/esco/reference/SkillGraph_esco_reference.jsonl
skillgraph_pilot_v4/
  syllabus-documents/         private registered source files
  document-versions/         course code/hash/format
  inbox/                     optional course-code.txt materials for screening
  approved/                  version-bound human approvals
  runs/<batch>/
    start.json, raw.json, syllabus.jsonl, esco.jsonl
    sources.json, approved.json, review.json, quality.json
    job_matches.json, course_matches.json
    eurojobs_raw.json, eurojobs_normalized.json, eurojobs_skill_links.json
    dashboard.html, success.json OR failure.json
  facts/<batch>/rows.jsonl
  queries/                    Athena query outputs
```

Raw ad descriptions and evidence snippets are private. The public-ready repo includes only aggregate outputs, pinned reference metadata, code, tests and a version-matched dashboard. The fact table uses JSON Lines for simple interoperability; Parquet/columnar partitioning and retention policies would be better at higher scale, but are not claimed as deployed for v4.

## Scalability options (not deployed)

Separate ingestion/parsing/integration tasks; Step Functions retries and catches per source; source-specific watermark/manifest and DLQ; partition by date plus batch, compact to Parquet; DynamoDB idempotency key (scheduled delivery) and a manifest pointer; institution-managed course catalog; limited IAM roles and KMS; maintain sufficient approved source access; alert action and monitoring of data freshness/coverage. See [costs](09_costs.md) and [limitations](10_limitations_rubric.md).

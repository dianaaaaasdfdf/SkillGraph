# 3. Pipeline architecture and data model

## AWS architecture

```mermaid
flowchart LR
    S["EventBridge<br/>Daily 09:00 Europe/Berlin"] --> W["Step Functions<br/>RunPilot"]
    W --> L["Lambda · Python 3.12<br/>Ingest · validate · match · optimize"]
    W -. "execution metrics" .-> M["CloudWatch alarms"]
    A["Arbeitnow API"] --> L
    B["EuroJobs.ai API"] --> L
    C["Corvinus public course pages"] --> L
    D["Private S3<br/>Syllabuses, registry, ESCO, curated evidence"] --> L
    V["Curriculum reviewer"] -->|Version-specific approval| D
    L -->|Separate batch| F["S3 JSONL facts and raw snapshots"]
    G["Glue Data Catalog<br/>Schema and partition projection"] -. "metadata" .-> Q["Athena SQL"]
    F -->|Query data| Q
    Q -->|Reconciled results| L
    L --> H["S3 HTML dashboard and JSON report"]
    H -->|Snapshot export / manual import| P["Power BI Desktop"]
    H --> U["Programme director and career services"]
    P --> U
```

I deployed the final workflow and Lambda function under the name `skillgraph-pilot-v4` in the us-east-1 region. The Standard Step Functions workflow contains one Task called `RunPilot`, with a 615-second timeout. The Lambda function has 1,024 MB of memory and a 600-second timeout. The stages in the diagram all run sequentially inside this function. EventBridge passes the scheduler name, scheduled timestamp and execution ID to the workflow.

I chose a serverless architecture because the pipeline needs to run periodically, rather than require a server that stays active all day. Each AWS service has a specific role:

| AWS service | Why I used it |
|---|---|
| Amazon S3 | Store source data, separate runs, reference datasets and reports |
| AWS Lambda | Collect and process data without managing a server |
| AWS Step Functions | Start the processing task and record execution success or failure |
| AWS Glue Data Catalog | Register the schema and location of the external Athena table |
| Amazon Athena | Integrate the datasets using SQL directly over S3 |
| EventBridge Scheduler | Start the workflow at a defined time |
| CloudWatch | Monitor failed and timed-out workflow executions |

## How the data moves through the pipeline

1. The scheduler starts the workflow, which writes a start record for the new run.
2. Lambda collects the Arbeitnow JSON pages and stores the original API responses.
3. It validates the records, removes duplicates and identifies relevant job titles.
4. It reads the course evidence and ESCO reference, records their hashes and stores a copy for the run.
5. It checks the public syllabus pages, processes available registered course files from S3, discovers new private S3 registrations. Approvals must match the document hash.
6. It matches keywords in the primary job descriptions and course evidence, then collects EuroJobs records and maps the skill tags separately.
7. It stores the combined skill records as JSONL in a partition specific to the Lambda request ID. Athena runs the join separately for each job source, and Python checks the resulting unmatched pairs.
8. It calculates the KPIs, skill combinations, job-group comparisons, changes between snapshots and workshop options. The results are saved as HTML and JSON.
9. After successfully generating the dashboard, Lambda writes a success record. If the run fails, it writes a failure record and returns the error to the workflow. Previous runs remain unchanged.

## Data model

| Entity | Grain | Key | Representative fields |
|---|---|---|---|
| Primary normalized job | One source ad | `arbeitnow:<slug>` | title, description, company, location, candidate flag |
| Secondary normalized job | One source ad | `eurojobs:<id>` | title, company, country, seniority, candidate flag |
| Job-skill | One distinct ad-canonical skill | job_id + skill_name | source field, ESCO URI if mapped, mapping status |
| Course evidence | One curated course topic/evidence row | course_id + skill phrase + source | include_for_coverage, location, evidence type |
| Course-skill | One recognized course-skill association (may have multiple evidence rows) | course_id + skill_name | evidence metadata, rule mapping |
| Athena integrated fact | One job/course skill association | batch + kind + item_id + skill | kind=job, secondary_job or course |
| Run / dashboard | One invocation | batch | timestamps, quality counts, sources, KPIs, optimizer, status |

The integrated table is `skillgraph_db.sg_pilot_v4`. I registered it as an external table in the Glue Data Catalog using SQL DDL. Each execution has its own batch partition, which Athena identifies using partition projection. This avoids having to run a crawler for every batch.

The query filters both the job and course skill records to the same batch, selects distinct course skills and uses a LEFT JOIN to find job skills without a documented match. Selecting distinct course skills is important because multiple courses may mention the same skill and would otherwise increase the job-skill link count incorrectly. I ran the same comparison separately for each job source.

## S3 storage

Existing bucket: `skillgraph-lsda-2026`. The current release uses an isolated prefix:

```text
clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl
clean/esco/reference/SkillGraph_esco_reference.jsonl
skillgraph_pilot_v4/
  syllabus-documents/         private registered source files
  course-registry/            dynamic registration metadata (29 Dec update)
  document-versions/         course code/hash/format
  approved/                  version-bound human approvals
  runs/<batch>/
    start.json, raw.json, syllabus.jsonl, esco.jsonl
    course_registry.json       registry and validation errors (29 Dec update)
    sources.json, approved.json, quality.json
    job_matches.json, course_matches.json
    eurojobs_raw.json, eurojobs_normalized.json, eurojobs_skill_links.json
    dashboard.html, success.json OR failure.json
  facts/<batch>/rows.jsonl
  queries/                    Athena query outputs
```

The optional TXT inbox and `review.json` were part of the December version and were retired on 1 January 2027. Historical S3 run objects are retained.

The raw job descriptions, course files and text excerpts remain in private S3 storage. On GitHub I included the aggregate results, reference metadata, code, tests and the generated dashboard. I used JSON Lines (JSONL) for the final fact table because it is easy to write from Python and query with Athena. For a larger implementation I would consider Parquet and a retention policy to reduce storage and query costs.

## How the architecture could be extended

The current Lambda processes all stages in sequence, which is sufficient for the tested sample. At a larger scale I would separate the API ingestion, syllabus extraction and analytical processing into individual tasks, configure retries and error handling per source, and add a dead-letter queue. I would also use date and batch partitions with Parquet, avoid duplicate deliveries through an idempotency key, store a pointer to the latest successful report and configure separate IAM roles, encryption and alert notifications. An institutional course catalogue would support future programmes. These are proposed improvements; they were not deployed in the final pilot. See [costs](09_costs.md) and [limitations](10_limitations_rubric.md).

## Power BI reporting layer

The Power BI Desktop report imports aggregate CSV results exported from the recorded AWS run, including the manual Athena validation exports. A shared scope dimension connects cohort-level tables, while full-sample comparisons remain independent. This reporting layer sits downstream of AWS and does not change the scheduled workflow. See [the report and model notes](../powerbi/README.md). Power BI has no configured automatic refresh or direct Athena connection.

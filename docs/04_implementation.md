# 04 — Implementation and transformation logic

This chapter explains the two deployed Python Lambda functions and the SQL analysis developed for SkillGraph. The implementation aims to be understandable and reproducible: key rules are visible in the source code rather than hidden in a third-party machine-learning model.

## 4.1 Job ingestion Lambda

The function `skillgraph-pipeline` runs on **Python 3.12**, with **1,024 MB** configured memory. The AWS bucket is `skillgraph-lsda-2026`, region `us-east-1`. Its source is available in [`src/ingestion/lambda_function.py`](../src/ingestion/lambda_function.py).

**Live ingestion process:**

1. Generate a UTC run ID and acquire the live S3 lock through a conditional `PutObject` request (`IfNoneMatch='*'`). If the lock is already held, the function raises an error rather than starting another live merge.
2. Fetch up to five API pages. The current Python code uses `urllib`, a request timeout and short pauses between pages.
3. Validate that each page contains job data. Reject individual job records without an identifier (`slug`/URL) or description, and deduplicate IDs inside the retrieved batch.
4. Compute a SHA-256 fingerprint from title, company, location, description and URL. Compare each record with the persistent S3 master and count new, updated and unchanged records.
5. Write the master, preliminary candidate file and Athena-ready `jobs.jsonl`. The title-based candidate filter contains **14 keyword patterns**, including `data analyst`, `data engineer`, `analytics engineer` and `machine learning engineer`.
6. Write a run report to `runs/`; release the S3 lock in `finally`.

The changed-record count reflects **fingerprint differences**, not necessarily a meaningful change to skills or vacancy conditions. The master is cumulative; no expiry or deletion detection is implemented.

**Replay mode** reads a saved `raw/jobs/` batch and calculates differences against the current master without writing the production master, candidates or analytical JSONL. It still writes a diagnostic run report. This was explicitly tested with `persisted_live_outputs: false`; it prevents an old replay test from rolling back current job content.

Example invocations:

```json
{"mode":"live"}
```

```json
{"mode":"replay","raw_key":"raw/jobs/batch_20261124_193006_415632.json"}
```

**Limitations.** The lock safeguards a single ingestion writer in the tested normal path, but a collision test and full workflow-level serialization were not completed. A crash may leave a stale lock requiring manual inspection. The candidate flag is a first-stage **job-title** filter and does not validate region, seniority or mandatory skill requirements.

## 4.2 Skill extraction Lambda

The second function, `skillgraph-skill-extractor`, runs separately, also on **Python 3.12** with **1,024 MB** configured memory. Source: [`src/extraction/lambda_function.py`](../src/extraction/lambda_function.py).

**Inputs:**

```text
clean/jobs/analytics/jobs.jsonl
clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl
clean/esco/reference/SkillGraph_esco_reference.jsonl
```

**Outputs:**

```text
curated/job_skills/latest/job_skill_matches.jsonl
curated/course_skills/latest/course_skill_matches.jsonl
quality/skill_extraction/latest/report.json
runs/skill_extraction/report_<RUN_ID>.json
```

**Processing logic.** The function reads line-delimited JSON using newline separation, strips basic HTML tags, decodes entities and applies **37 named regular-expression rules**. A rule records its matched phrase and surrounding text as evidence, plus an ESCO URI only when its configured label matches a unique concept in the reference data. Otherwise the skill remains a `TECHNOLOGY_TAG`. One rule produces at most one link per job; a job can match multiple skills.

The course integration uses explicit syllabus-phrase lists attached to each rule. It includes only evidence marked `include_for_coverage = true` and retains `DIRECT_TOPIC` or `RELATED_TOPIC` for interpretation. A topic can be related without documenting hands-on mastery of a specific technology.

**Quality correction.** We manually inspected examples and discovered that a permissive Spark rule matched “spark new ideas”. The rule was changed to recognize product-specific contexts, including `PySpark`, `Apache Spark` and capitalized `Spark`. We also narrowed `Git` to avoid treating generic `GitHub` references as direct Git evidence. This reduced false or questionable positives in the earlier sample. It does **not** mean the complete 37-rule dictionary has a measured precision or recall score.

## 4.3 Glue and Athena integration

AWS Glue crawlers registered data from the S3 sources in `skillgraph_db`. The main tables are `sg_catalog`, `sg_skill_evidence`, `sg_reference`, `sg_analytics`, `sg_js_latest` and `sg_cs_latest`. The crawlers are run on demand; they are **not** part of the deployed two-Lambda state machine.

| Dataset | Verified result at final analysis |
|---|---:|
| Course catalog | 9 courses |
| Syllabus topic evidence | 71 topic rows |
| ESCO reference | 13,939 unique concept URIs |
| Job master following final live run | 3,026 source job IDs |
| Preliminary analyzed job candidates | 115 |
| Candidate jobs with ≥1 rule match | 112 |
| Distinct job–skill relationships | 680 |
| Curated course–skill evidence links | 18 |
| Distinct skill types observed in jobs | 35 of 37 rules |

The final Athena data-quality check found **zero orphan job–skill links** and **zero duplicate `(job_id, skill_name)` pairs**. This validates the relationships in the saved cohort, but not the semantic correctness of every skill mention.

The SQL layer creates `sg_final_skill_comparison` and `sg_review_priorities`. Job demand is measured as:

\[
\text{Demand percentage}_s = 100 \times \frac{\text{Distinct candidate jobs mentioning skill }s}{115}
\]

For example, Python appears in 83 of 115 candidate jobs (72.2%), and SQL appears in 69 (60.0%). This counts **mentions in descriptions**, which may be optional, contextual or historical—not necessarily required competencies.

## 4.4 Skill co-occurrence and proposed workshop optimization

The analysis joins job–skill records to count which technologies appear together. It then evaluates **six proposed workshop modules**, each with an *illustrative* teaching-hour cost and target-technology list. Athena SQL enumerates all **63 nonempty module combinations**, removes those above the chosen hours budget, and ranks the feasible combinations by either:

- `MAX_LINKS`: number of distinct job–skill relationships targeted;
- `MAX_JOBS`: number of distinct advertisements mentioning at least one targeted skill.

Budget scenarios of 8, 10, 12, 14 and 16 hours were tested. The final **115-job** 12-hour `MAX_LINKS` plan selected **Lakehouse Engineering (5h), Analytics Engineering (4h) and Cloud Data Warehouses (3h)**, covering **199 job–skill relationships across 67 advertisements**. `MAX_JOBS` selected a different 12-hour plan covering **186 links across 73 advertisements**. These outcomes quantify *observed technology mentions targeted*; they do not measure teaching effectiveness or graduate employability.

## 4.5 Physical snapshots and reproducibility

Athena `CREATE TABLE AS SELECT` created two Snappy Parquet datasets after the final successful workflow execution. These tables are deliberately immutable analytical evidence for this submission:

| Final table | Verified check |
|---|---|
| `skillgraph_db.sg_skill_comparison_snapshot_20261129_final_v2` | 37 skill rows; 35 with observed mentions; 115 candidates |
| `skillgraph_db.sg_optimization_snapshot_20261129_final` | 10 rows; 5 budgets; 2 objectives |

The first skill-snapshot attempt failed because a timestamp with timezone was not supported for the CTAS output type. The successful `_v2` statement serialized the snapshot time as an ISO-8601 UTC string and used a new empty S3 output prefix. Athena CTAS should not be repeated against a nonempty destination.

The repository includes the successful creation queries separately from their validation queries. Unlike the live `latest` data and Athena views, these Parquet snapshots **do not update automatically** when the API changes.

## 4.6 Orchestration and monitoring

The deployed Step Functions Standard workflow, `skillgraph-workflow`, invokes `IngestJobs` and then `ExtractSkills`. Its input is supplied through `ingestion_event`, and the execution outputs retain both Lambda results. The final recorded execution on **29 November 2026** succeeded with both stages and took approximately **12.7 seconds**. See [the verified execution report](appendix/final_execution.md) and the sanitized [deployed state machine definition](../workflows/state_machine_deployed_REDACTED.asl.json).

The current state machine does not contain explicit `Choice` states checking application-level error payloads, automatic Glue crawler executions or automatic Athena snapshot refreshes. The daily EventBridge schedule exists but remains **disabled**; CloudWatch includes a failure alarm with no notification destination. These are important distinctions between the implemented prototype and a production-ready always-on system.

For full commands, source-file locations and expected checks, see the [reproducibility guide](10_reproducibility.md) and [data-quality chapter](05_data_quality.md).

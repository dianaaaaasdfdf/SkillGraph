# Final cohort validation

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../05_quality.md).


## Source and scope

The project author's AWS Step Functions screenshot shows both `IngestJobs` and `ExtractSkills` succeeded during the latest lab session. The following aggregate results were returned by the Athena query against `skillgraph_db.sg_analytics`, `sg_js_latest` and `sg_cs_latest`. They were supplied in the conversation, not independently downloaded from AWS.

| Metric | Observed result | Meaning |
|---|---:|---|
| Preliminary title-filtered candidate jobs | **115** | Job IDs selected by the current rule-based title filter |
| Jobs with ≥1 detected skill | **112** | At least one dictionary match in the description |
| Jobs with no detected skill | **3** | Derived: 115 − 112 |
| Job–skill link records | **680** | Rows in the latest curated job-skill table |
| Distinct skills detected in jobs | **35** | Observed skill names; extractor contains 37 rules |
| Course–skill evidence links | **18** | Rows in latest curated course-skill table |
| Courses with linked evidence | **7** | Distinct course IDs with matched evidence |
| Detection coverage | **97.4%** | 112 ÷ 115 × 100; **not precision or recall** |

## Verified job–skill record integrity

The author reran Athena reconciliation against the 115-candidate cohort: **112 valid jobs with extracted skills, 0 orphaned job–skill links, and 0 duplicate `(job_id, skill_name)` pairs**. These checks confirm record integrity at the curated-table grain; they do not measure semantic extraction accuracy.

## Current observed skill-demand ranking

The following 35-row ranking was exported in text from Athena by the project author on 29 November 2026. Denominator: **115 preliminary candidate advertisements**. The full table is stored in [`results/skill_demand_ranking_115jobs_20261129.csv`](../../results/skill_demand_ranking_115jobs_20261129.csv).

| Skill / technology | Jobs | Share | Documented courses | Evidence status |
|---|---:|---:|---:|---|
| Python | 83 | 72.2% | 1 | RELATED_EVIDENCE |
| SQL | 69 | 60.0% | 1 | DIRECT_EVIDENCE |
| Data Engineering | 40 | 34.8% | 0 | NEEDS_CURRICULUM_REVIEW |
| Machine Learning | 40 | 34.8% | 1 | DIRECT_EVIDENCE |
| Databricks | 31 | 27.0% | 0 | NEEDS_CURRICULUM_REVIEW |
| Apache Spark | 30 | 26.1% | 0 | NEEDS_CURRICULUM_REVIEW |
| Data Pipelines | 28 | 24.3% | 1 | DIRECT_EVIDENCE |
| AWS | 26 | 22.6% | 1 | DIRECT_EVIDENCE |
| Azure | 25 | 21.7% | 0 | NEEDS_CURRICULUM_REVIEW |
| Git | 24 | 20.9% | 0 | NEEDS_CURRICULUM_REVIEW |
| dbt | 23 | 20.0% | 0 | NEEDS_CURRICULUM_REVIEW |
| Airflow | 20 | 17.4% | 0 | NEEDS_CURRICULUM_REVIEW |
| Kubernetes | 18 | 15.7% | 0 | NEEDS_CURRICULUM_REVIEW |
| Google Cloud | 17 | 14.8% | 0 | NEEDS_CURRICULUM_REVIEW |
| Data Modeling | 17 | 14.8% | 2 | RELATED_EVIDENCE |
| Docker | 17 | 14.8% | 0 | NEEDS_CURRICULUM_REVIEW |
| Power BI | 16 | 13.9% | 2 | DIRECT_EVIDENCE |
| Snowflake | 15 | 13.0% | 0 | NEEDS_CURRICULUM_REVIEW |
| BigQuery | 14 | 12.2% | 0 | NEEDS_CURRICULUM_REVIEW |
| PyTorch | 13 | 11.3% | 0 | NEEDS_CURRICULUM_REVIEW |

A selected top-20 view is shown here for readability; the CSV preserves all 35 rows and includes the specific-technology versus broad-skill classification. Direct evidence, related evidence and no matched evidence are distinct statuses. The percentages are keyword-based job-description mentions, not verified mandatory hiring criteria.

## Current optimization results (completed)

The author ran [`sql/11_refresh_optimization_both_objectives.sql`](../../sql/11_refresh_optimization_both_objectives.sql) and supplied all ten Athena result rows for the **115-candidate** population. The table is preserved as [`results/optimization_both_objectives_115jobs_20261129.csv`](../../results/optimization_both_objectives_115jobs_20261129.csv).

For **12 hours**, the primary **MAX_LINKS** plan is **Lakehouse Engineering + Analytics Engineering + Cloud Data Warehouses**, targeting **199 unique job–skill links across 67 jobs**. The **MAX_JOBS** plan selects **Lakehouse Engineering + Cloud Data Warehouses + ML Development Tools**, targeting **186 links across 73 jobs**. Both are hypothetical workshop packages and use observed technology mentions as their scoring basis, not evidence of learning outcomes.

The five-budget and two-objective tables, objective definitions, and the change from the historical 106-job plan are discussed in [07 — Curriculum Optimization](../07_optimization.md).

## What is not yet established

1. **Dated physical Parquet snapshots:** the refreshed skill comparison is saved as `sg_skill_comparison_snapshot_20261129_final_v2` (37 rows, 35 job-observed skill types, denominator 115). The earlier 37-row snapshot is historical and should not be overwritten. The 10-row optimization snapshot `sg_optimization_snapshot_20261129_final` has also been created and verified.
2. **Execution audit export:** completed. The two Lambda business-result payloads and UTC timestamps are preserved in [23 — Final execution](final_execution.md). Full AWS event-history export is optional.
3. **Extraction validity:** manually review a stratified set of true positive and false positive detections; 97.4% detection coverage is not an accuracy metric.
4. **Deployment and cost evidence:** the actual workflow definition was exported. Scheduler delivery remains untested while disabled; measured usage/cost assumptions are still being collected.

**Source provenance:** Counts, demand rankings, optimization scenarios and end-to-end payloads were supplied by the project author from AWS Athena and Step Functions. The package is a local working copy; it has not independently queried AWS. The two refreshed Parquet snapshots were created and verified in the author's AWS account.

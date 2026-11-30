# SkillGraph — University-to-Job-Market Intelligence

**AWS data engineering project | Large-Scale Data Architectures | BSc Data Science in Business**  
Corvinus University of Budapest · **Evidence cutoff: 29 November 2026** · Python, AWS, SQL

SkillGraph is a university-to-job-market intelligence prototype. It collects real job advertisements, extracts technical skill mentions, compares them with documented course topics, and evaluates possible introductory workshops within a limited teaching-hour budget. It is designed to support evidence-based **curriculum review**, not to rank students, certify graduates, or claim that a technology absent from a syllabus is not taught.

This repository contains the AWS Lambda code, reference datasets, Athena SQL, architecture, run evidence, results, tests, and technical documentation. **The final analysis uses 115 preliminary data-role advertisements from a bounded API sample dated 29 November 2026.**

![SkillGraph AWS architecture](architecture/skillgraph_architecture.png)

*Figure 1. Simplified implemented data flow. Step Functions runs the two Lambda functions; Glue crawlers and Athena analysis were operated separately on demand. The daily EventBridge schedule exists but is disabled.* [Editable diagram](architecture/skillgraph_architecture.mmd) · [Technical architecture](docs/03_architecture.md)

## Contents

1. [Business problem and motivation](#1-business-problem-and-motivation)
2. [Stakeholders and expected value](#2-stakeholders-and-expected-value)
3. [Objectives, scope and business questions](#3-objectives-scope-and-business-questions)
4. [Data sources and integration](#4-data-sources-and-integration)
5. [AWS architecture and design choices](#5-aws-architecture-and-design-choices)
6. [Implementation and transformation steps](#6-implementation-and-transformation-steps)
7. [KPIs and verified results](#7-kpis-and-verified-results)
8. [Findings and curriculum optimization](#8-findings-and-curriculum-optimization)
9. [Data quality, testing and execution evidence](#9-data-quality-testing-and-execution-evidence)
10. [Costs and operational feasibility](#10-costs-and-operational-feasibility)
11. [How to reproduce the project](#11-how-to-reproduce-the-project)
12. [Repository structure](#12-repository-structure)
13. [Limitations, responsible use and future work](#13-limitations-responsible-use-and-future-work)
14. [Sources and documentation](#14-sources-and-documentation)

## 1. Business problem and motivation

**Problem.** The terminology used in job advertisements is not the same as the terminology used in university course descriptions. An employer may ask for Databricks, dbt, SQL, PySpark, or cloud platforms, while an academic document may describe data warehousing, databases or statistical modelling. Students and programme coordinators must manually inspect both kinds of documents to understand which technologies are being mentioned in jobs and where related learning topics are documented.

A one-off manual review has three practical weaknesses:

- **Fragmented evidence:** job descriptions are unstructured, frequently updated and distributed across sources; syllabi have different formats and levels of detail.
- **Inconsistent comparison:** a branded tool is not always equivalent to a general course topic; missing words can be confused with missing teaching.
- **Limited decision support:** a long list of job-market technologies does not show which skills deserve review or how to choose among feasible workshop topics.

**Project response.** SkillGraph creates an inspectable pipeline connecting job descriptions, a standardized reference vocabulary and documented syllabus evidence. It estimates **observed skill mentions** in the sample, highlights topics for human curriculum review, and ranks **hypothetical** workshop combinations against stated hour budgets.

| Before: manual approach | With the SkillGraph prototype |
|---|---|
| Search job sites and read advertisements one by one | Collect batches from a public API and keep dated raw records |
| Compare employer terms with syllabus phrases informally | Apply transparent extraction rules and controlled ESCO mappings |
| Produce non-reproducible lists of trending tools | Calculate dated skill-demand and course-evidence tables in Athena |
| Recommend workshops without a defined constraint | Compare feasible module combinations under explicit hour limits |

**Decision question:** *Which technical skills appear often in the collected data-role advertisements, what related teaching evidence exists in the reviewed Corvinus course materials, and which workshop topics deserve consideration under a limited time budget?*

The project is a **decision-support demonstration**. No actual curriculum change, student outcome or employer hiring result was evaluated. [Full business case](docs/01_business_case.md)

## 2. Stakeholders and expected value

| Stakeholder | Question or decision | Potential project value |
|---|---|---|
| **Data Science in Business students** | Which tools are commonly named in sampled data-job advertisements? | A source-backed starting point for portfolio projects and independent learning |
| **Programme coordinators / curriculum committee** | Which named technologies warrant checking against current teaching? | Ranked review priorities with clear evidence and uncertainty flags |
| **Course instructors** | Does the extraction reflect what a course actually covers? | Traceable syllabus statements, source locations and direct/related evidence categories |
| **University career advisers** | Which practical topics may be relevant for short training sessions? | Examples of complementary tools found together in job descriptions |

The university is the **potential user**, not a confirmed client or deployment partner. The benefits above are expected uses of the outputs, **not measured impact**. Before operational use, instructors would need to validate the evidence, programme staff would need to define target roles, and students would need to give feedback on usefulness.

## 3. Objectives, scope and business questions

The implementation addresses five objectives:

1. **Acquire and preserve job data:** ingest live Arbeitnow records into S3, retaining source identifiers, source URLs and collection timestamps.
2. **Make processing repeatable:** deduplicate records and distinguish new, changed and unchanged advertisements; support non-destructive replay tests.
3. **Extract and normalize skills:** detect controlled technology names, attach a validated ESCO URI where possible, and record matching evidence.
4. **Compare demand with documentation:** join the job–skill records to reviewed course–topic evidence without treating an unmatched phrase as a confirmed gap.
5. **Support a constrained choice:** evaluate six illustrative workshop options using two objectives and multiple teaching-hour limits.

**In scope:** a five-page-per-run public job API sample; one Corvinus BSc programme; English ESCO reference concepts; Python-based ingestion/extraction; AWS data-lake storage; Glue/Athena SQL; a dated, inspectable analytical snapshot.

**Out of scope:** a representative EU labour-market survey, automated assessment of student ability, a complete syllabus audit, implementation of workshops, tracking graduate employment, and a production-ready continuously scheduled system.

## 4. Data sources and integration

Three different source types are needed because none answers the business question alone.

| Data source | What it contributes | How it was obtained | Recorded scope and limitation |
|---|---|---|---|
| **Arbeitnow Job Board API** | Job title, description, employer, location, publication data and URL | Python Lambda fetches up to 5 pages per live run | Final batch: **1,464 unique source records**; **3,026** cumulative IDs in the master; **115** preliminary data-role candidates |
| **ESCO classification (European Commission)** | Structured skill concepts, preferred names and stable URIs | Prepared English CSV → JSONL reference in S3 | **13,960** source rows, **13,939** distinct concept URIs; not every commercial tool has a suitable mapping |
| **Corvinus course and syllabus evidence** | Course names and sourced topic phrases | Manually reviewed course documents → JSONL | **9** catalog courses, **71** topic statements; **18** eligible course–skill evidence links across **7** courses |

The candidate jobs are identified using 14 job-title keyword patterns, such as *data analyst*, *data engineer* and *machine learning engineer*. This is a preliminary relevance filter, **not** validated EU geography, junior-level suitability, or mandatory skill classification. Some records may be from the UK, Switzerland or remote roles.

**Grain and joins.** The analytical model uses one row per stored job, one per ESCO concept, one per course or topic statement, and separate many-to-many **job–skill** and **course–skill** relationships. Skill demand uses distinct job IDs to avoid counting the same skill repeatedly within one advertisement.

**Interpretation rule.** A course marked `DIRECT_TOPIC` contains a reviewed, matching topic phrase. A `RELATED_TOPIC` is weaker evidence. A skill marked `NEEDS_CURRICULUM_REVIEW` has no eligible match in the current material; this is **not proof** that the skill is missing from teaching. [Data provenance, refresh policy and source restrictions](docs/02_data_sources.md)

## 5. AWS architecture and design choices

The project was built in **AWS Academy Learner Lab, us-east-1**, using a serverless batch design. The implemented workflow is deliberately smaller than a full production platform.

| Component | Purpose | Status in this project |
|---|---|---|
| **AWS Lambda — ingestion** (`skillgraph-pipeline`) | API pagination, record validation, SHA-256 change detection, S3 master updates | Deployed and tested |
| **AWS Lambda — extraction** (`skillgraph-skill-extractor`) | Rule-based matching, ESCO lookup, course-evidence integration | Deployed and tested |
| **Amazon S3** | Raw batches, clean job master, source references, curated JSONL, dated Parquet results | Used for data lake and outputs |
| **AWS Step Functions Standard** | Run ingestion and then extraction in sequence | Live two-stage execution succeeded |
| **AWS Glue Data Catalog / crawlers** | Discover and register JSONL schemas | Run manually, outside the state machine |
| **Amazon Athena** | SQL aggregation, course comparisons, integrity checks, optimization and CTAS | Queries and frozen results verified |
| **Amazon CloudWatch** | Logs, duration evidence and a workflow-failure alarm | Configured; alarm has no email action |
| **Amazon EventBridge Scheduler** | Potential daily execution | Configured **but disabled** |

**Why these services?** API batches are modest, so a scheduled or on-demand serverless process is simpler than running persistent servers or a streaming platform. S3 retains raw data for audits, while Glue and Athena make different JSONL datasets queryable with SQL. Step Functions exposes the execution order. Keeping snapshots in Parquet separates reproducible historical results from mutable `latest/` outputs.

**What is *not* automated:** the deployed state machine does not start Glue crawlers, run Athena views, create final Parquet snapshots or guarantee unattended recovery. These were separate, documented activities. [Architecture and S3 layout](docs/03_architecture.md) · [Workflow audit](docs/appendix/workflow_audit.md)

## 6. Implementation and transformation steps

### A. Ingest and clean job data

1. Invoke the ingestion Lambda in `live` mode and create a UTC run ID.
2. Fetch at most five Arbeitnow API pages and preserve the batch in `raw/jobs/`.
3. Reject individual records missing a stable source ID or description; deduplicate within the batch.
4. Normalize selected fields and compute SHA-256 content fingerprints.
5. Compare against `clean/jobs/jobs_master.json`, classifying each retrieved job as **new**, **updated** or **unchanged**.
6. Write updated master records, preliminary candidate IDs, an Athena-ready `jobs.jsonl`, and the run report.

In `replay` mode, the function compares a saved raw batch against the current master **without overwriting live master, candidate or analytical files**. The S3 conditional-create lock protects the normal live ingestion writer; overlapping whole-workflow runs are not fully serialized.

### B. Identify job skills and course evidence

The extraction Lambda reads the analytical jobs JSONL, prepared ESCO JSONL and verified course-topic evidence. It removes basic HTML markup, decodes entities and applies **37 named regular-expression patterns**. A rule records the triggering phrase and text evidence and emits at most one `(job_id, skill_name)` relationship per job.

An ESCO concept URI is attached only when a configured preferred label resolves unambiguously in the reference. Otherwise, a named product remains a **technology tag**. Reviewed syllabus phrases create `DIRECT_TOPIC` or `RELATED_TOPIC` links when eligible. This is intentionally explainable **rule-based extraction, not a trained machine-learning or LLM model**.

### C. Query and preserve the results

Glue catalogs source and curated JSONL. Athena SQL joins jobs, extracted skills, ESCO reference terms, and course evidence. The SQL scripts validate uniqueness, calculate demand and curriculum evidence, identify review priorities, analyze co-occurrence, and evaluate feasible module selections.

Two Athena CTAS statements froze the 29 November results as **Snappy Parquet**:
- `skillgraph_db.sg_skill_comparison_snapshot_20261129_final_v2` — 37 rule rows, 35 observed skills, 115-job denominator.
- `skillgraph_db.sg_optimization_snapshot_20261129_final` — 10 scenarios: 5 hour budgets × 2 objectives.

The original snapshot prefixes must not be overwritten. See [implementation details](docs/04_implementation.md), [SQL execution order](sql/00_execution_order.md), and [snapshot evidence](docs/appendix/snapshot_manifest.md).

## 7. KPIs and verified results

All results below refer to the **final 29 November 2026 analytical cohort**, unless otherwise stated.

| KPI / audit metric | Definition or method | Verified result |
|---|---|---|
| **Cumulative stored jobs** | Distinct Arbeitnow source IDs retained across ingestion runs | **3,026** |
| **Jobs collected in final live batch** | Unique IDs returned by the latest five-page API collection | **1,464** |
| **Incremental processing** | New / changed-fingerprint / unchanged IDs in that batch | **150 / 665 / 649** |
| **Preliminary data-role candidates** | Title-keyword-matched jobs in the current analysis | **115** |
| **Skill detection coverage** | Candidates with ≥1 detected skill / all candidates | **112 / 115 = 97.4%** |
| **Job–skill links** | Distinct `(job_id, skill_name)` pairs | **680** |
| **Observed skill types** | Skill rules with at least one match | **35 of 37** |
| **Course evidence** | Reviewed course–skill links / represented courses | **18 links / 7 courses** |
| **Data integrity** | Orphan job–skill links; duplicate job–skill pairs | **0; 0** |

Three analytical measures drive the business decision:

- **Observed demand rate:** distinct candidate jobs mentioning a named skill ÷ 115 × 100. It measures **mentions**, not vacancies explicitly requiring the skill.
- **Documented course coverage:** distinct reviewed courses with eligible linked topic evidence for a named skill. Zero indicates **no match in the provided materials**.
- **Review priority:** the observed demand rate for specific technologies currently flagged `NEEDS_CURRICULUM_REVIEW`; it is **not a proven educational skill gap**.

The additional quality indicator, **97.4% detection coverage**, is **not precision or recall**. It only means at least one dictionary skill was found in 112 of the 115 preliminary candidates. [KPI formulas, source tables and caveats](docs/06_kpis_and_results.md)

## 8. Findings and curriculum optimization

### Which skills appeared most frequently?

| Skill / technology | Jobs mentioning it | Share of 115 | Current course-evidence interpretation |
|---|---:|---:|---|
| **Python** | 83 | 72.2% | Related syllabus topic |
| **SQL** | 69 | 60.0% | Direct syllabus topic |
| **Machine Learning** | 40 | 34.8% | Direct syllabus topic |
| **Databricks** | 31 | 27.0% | Needs curriculum review |
| **Apache Spark** | 30 | 26.1% | Needs curriculum review |
| **Azure** | 25 | 21.7% | Needs curriculum review |
| **Git** | 24 | 20.9% | Needs curriculum review |
| **dbt** | 23 | 20.0% | Needs curriculum review |

An advertisement can mention several technologies, so percentages do not sum to 100%. The rightmost column is an **evidence status within the reviewed documents**, not a statement about total course content.

![Observed skill demand](figures/job_skill_demand_115jobs.png)

*Figure 2. Selected technology mentions in the 115-job cohort.* [Complete 35-skill ranking](results/skill_demand_ranking_115jobs_20261129.csv)

### Moving from observations to a possible decision

Six **illustrative** short-workshop options were defined for the analysis. Their content, duration and availability were assumed for the project; they are not approved or existing Corvinus courses.

| ID | Proposed workshop | Assumed hours | Example technologies |
|---|---|---:|---|
| M1 | Lakehouse Engineering | 5 | Databricks, Apache Spark, Azure |
| M2 | Analytics Engineering | 4 | dbt, Git, Airflow |
| M3 | Platform Engineering | 3 | Docker, Kubernetes, Terraform |
| M4 | Cloud Data Warehouses | 3 | Snowflake, BigQuery, Google Cloud |
| M5 | ML Development Tools | 4 | PyTorch, Docker, Git |
| M6 | Streaming Technologies | 3 | Kafka, Scala, Apache Spark |

Athena enumerated **all 63 nonempty combinations** of six modules, discarded combinations exceeding the hour cap, and scored the remaining options using two different business objectives:

- **MAX_LINKS:** maximize distinct job–skill mentions targeted by the chosen modules.
- **MAX_JOBS:** maximize distinct advertisements reached by at least one targeted skill.

Under an **illustrative 12-hour budget**:

| Objective | Selected workshops | Hours | Job–skill links targeted | Distinct jobs reached |
|---|---|---:|---:|---:|
| **MAX_LINKS** | M1 + M2 + M4 | **12** | **199** | **67** |
| **MAX_JOBS** | M1 + M4 + M5 | **12** | **186** | **73** |

**Interpretation:** maximizing distinct mentions targets **13 more skill links**, while maximizing unique job reach covers **six more advertisements**. The result changes depending on what decision-makers value. Neither option proves that graduates would become qualified for those jobs, and a course review is necessary before acting on it.

![Workshop budget sensitivity](figures/optimization_budget_sensitivity.png)

*Figure 3. Optimization sensitivity to assumed teaching-hour budgets.* Five budgets (**8, 10, 12, 14 and 16 hours**) × two objectives produced **10 saved scenarios**. [Full results](results/optimization_both_objectives_115jobs_20261129.csv) · [Optimization method and assumptions](docs/07_optimization.md)

## 9. Data quality, testing and execution evidence

The latest **live** Step Functions workflow completed successfully on **29 November 2026, 14:47:19–14:47:31 UTC** (about **12.734 seconds**). Both `IngestJobs` and `ExtractSkills` returned success. The saved execution payloads reconcile the 1,464 retrieved IDs, 3,026 cumulative jobs, 115 candidates, 680 job–skill links and 18 course-evidence links.

The project includes explicit quality controls:
- Batch-level deduplication and missing-field rejection.
- SHA-256 change detection and read-only production replay.
- Named extraction rules and retained triggering text for review.
- A correction to avoid treating ordinary-language “spark” as Apache Spark; more restrictive handling of Git references.
- ESCO mappings accepted only for unique eligible preferred labels.
- Source-linked `DIRECT_TOPIC` / `RELATED_TOPIC` evidence flags.
- Athena checks finding **no duplicate or orphaned candidate job–skill relationships**.
- Dated, immutable Parquet snapshots, with 106-job historical analyses kept separate.

A **30-link sample** was provisionally reviewed using evidence snippets; one clear semantic false positive was identified. Those assistant-assisted provisional labels **are not an independently validated precision estimate**. A separate human-labelled study would be needed for precision, recall and required/preferred-context evaluation.

### Evidence and files

| Evidence | Inspect |
|---|---|
| Deployed ingestion and extractor logic | [Ingestion Lambda](src/ingestion/lambda_function.py) · [Extraction Lambda](src/extraction/lambda_function.py) |
| State-machine structure | [Sanitized deployed workflow](workflows/state_machine_deployed_REDACTED.asl.json) |
| AWS workflow screenshots | [Successful execution](evidence/screenshots/step_functions_final_run.png) · [Monitoring](evidence/screenshots/step_functions_monitoring.png) |
| Actual recorded execution counts | [Final execution report](docs/appendix/final_execution.md) · [Run metadata](results/final_run/workflow_execution_summary_20261129.json) |
| Manual checking method and outcome | [Audit method](docs/appendix/manual_validation_method.md) · [Provisional findings](docs/appendix/manual_validation_results.md) |
| Offline repository validation | [Validation script](tests/validate_repo.py) |

**Operational distinction:** a normal S3 lock acquisition/release was observed, but concurrent collision handling and stale-lock recovery were **not** fully tested. The daily EventBridge schedule is **disabled**, and the CloudWatch failure alarm has no email notification destination. [Data quality](docs/05_data_quality.md) · [Operations](docs/08_operations.md)

## 10. Costs and operational feasibility

The project measured Lambda billed duration and memory **for the same successful 29 November live workflow**, then estimated a hypothetical month of **30 similar runs** in `us-east-1` using publicly listed on-demand rates and **no free-tier credits**. These numbers are **scenario calculations, not a bill or a production forecast**.

| Cost element | Assumption or observation | Illustrative amount |
|---|---|---:|
| Lambda compute and 60 requests | 30 runs × 12.027 GB-seconds/run across two 1-GB Lambdas | **$0.00603/month** |
| Step Functions Standard | 30 runs × 4 observed transitions | **$0.00300/month** |
| **Lambda + Step Functions subtotal** | Before applicable free-tier allowances | **$0.00903/month** |
| S3 Standard storage | 143 objects, 175,361,034 bytes held constant for a month | **$0.00376/month** |
| **Subtotal for these components only** | Excludes other services and S3 requests | **$0.01278/month** |

A recorded Glue crawler took **61 seconds** and displayed **0.037 DPU-hours**. Its *illustrative billed cost* may be closer to **$0.147 per run** if a 10-minute minimum and 2 billable DPUs apply; the actual billing quantity was not exported. Athena scans, Glue usage, CloudWatch, transfer and S3 requests can change the total substantially. The project's scheduler was **disabled**, so 30 daily executions are an **assumption**, not actual observed use.

**Design implication:** cost is low for the tiny Lambda/Step Functions workload, but the platform's recurring price depends strongly on crawler frequency, query volume, data growth and eligible free-tier/Academy conditions. [Measured durations, prices, calculations and exclusions](docs/09_costs.md)

## 11. How to reproduce the project

This is a **reproducible prototype**, not a one-click infrastructure deployment. The repository provides code and reference inputs, but does not publish credentials or the entire third-party job feed.

**Offline checks (no AWS credentials required):**

    python tests/validate_repo.py

This checks final result counts, reference rows, JSON validity, Python syntax and Markdown relative links. It is an **offline consistency test**, not a replacement for live AWS tests.

**AWS replication outline:**

1. Create an S3 bucket in `us-east-1`, and upload the supplied ESCO JSONL and reviewed course/evidence JSONL under the documented `clean/` prefixes.
2. Deploy the ingestion and extraction scripts as Python 3.12 Lambda handlers. Update the ingestion Lambda's hard-coded `BUCKET` value and the extraction Lambda's `SKILLGRAPH_BUCKET` environment variable for your account.
3. Give the functions narrowly scoped access to S3 and to their Step Functions invocations; the original Learner Lab `LabRole` is not portable.
4. Test ingestion using `{"mode":"live"}`, then use a known raw batch for the **read-only** `replay` test; run extraction and inspect its quality report.
5. Configure Glue tables under `skillgraph_db` for jobs, ESCO concepts, course catalog, topic evidence and the two curated relationship datasets.
6. Run SQL scripts in the documented order, verify the cohort and relational integrity, then create **new** dated Parquet CTAS output locations.
7. Deploy or adapt the sanitized Step Functions workflow and execute it manually. Keep EventBridge disabled until its permissions, error paths, locking and notifications are validated.

A future live API call will generally contain different advertisements. **Reproducing the exact 29 November figures requires the corresponding historical raw batch and consistent reference versions**, rather than simply rerunning the live API today.

[Complete AWS setup and query order](docs/10_reproducibility.md) · [Source and output data dictionary](docs/appendix/data_dictionary.md)

## 12. Repository structure

| Path | Contents |
|---|---|
| [`src/`](src/) | Two Lambda handlers, ESCO preparation, manual-review helper |
| [`data/`](data/) | Prepared ESCO files, verified course inputs and source manifests |
| [`architecture/`](architecture/) | Simplified diagram, editable Mermaid and additional design source |
| [`sql/`](sql/) | Athena views, validation queries, budget optimization and CTAS statements |
| [`workflows/`](workflows/) | Redacted deployed Step Functions ASL and separately marked proposal |
| [`results/`](results/) | 115-job demand ranking, 10 scenarios, recorded run metadata and review |
| [`figures/`](figures/) | Dated analytical charts |
| [`evidence/screenshots/`](evidence/screenshots/) | Selected sanitized AWS console evidence |
| [`docs/`](docs/) | Business case, methods, architecture, operations, cost model, limitations and appendix |
| [`tests/`](tests/) | Standard-library repository validation and instructions |

**Presentation files are intentionally not part of this repository version.** They can be added as a separate deliverable later.

## 13. Limitations, responsible use and future work

The project has several limits that matter when interpreting its findings:

- **Sampling bias:** one public API, five pages per run and title keyword filtering are not a representative EU vacancy census. Geographic, seniority and contract eligibility are not comprehensively validated.
- **Mentions, not requirements:** a tool name may appear in an employer overview or as a preference rather than a required competency.
- **Limited curriculum evidence:** nine catalog records and 71 source topics cannot describe every lecture, assessment or practical activity. Zero matched phrases cannot establish a skills deficit.
- **Incomplete skill vocabulary:** 37 explainable rules are intentionally narrower than the 13,939 ESCO reference concepts; vendor products without safe mappings remain tagged.
- **No confirmed learning outcomes:** workshop hours and module combinations are illustrative; no teaching, employability or student-outcome experiment was performed.
- **Prototype operations:** the two-Lambda workflow is tested, but continuous scheduling, alert delivery, strong concurrency control, full historical reprocessing and automatic CTAS refresh are not.
- **Data provenance:** the analysis is a dated snapshot. Do not mix the older 106-job cohort with the final 115-job findings.

**Responsible use:** treat skill rankings as prompts for human syllabus review, not judgments about instructors or graduates. Preserve source evidence, minimize redistribution of third-party job text, respect course-material rights, and keep AWS secrets and account identifiers out of the public repository. The ESCO classification is credited to the European Commission; its original reuse conditions apply. AI-assisted excerpt labels are marked provisional rather than passed off as independently verified assessments.

**Next steps:** independent manual precision/recall annotation; robust job-country and relevance checks; additional job sources; validated syllabus coverage with instructors; versioned run-specific output tables; controlled error-path and concurrency testing; and actual workshop feedback before curriculum decisions. [Limitations and prioritized improvements](docs/11_limitations.md)

## 14. Sources and documentation

**Primary inputs:** [Arbeitnow Job Board API](https://www.arbeitnow.com/api/job-board-api?page=1), [European Commission ESCO](https://esco.ec.europa.eu/en), and reviewed Corvinus Data Science in Business course documents documented in [the source manifests](data/manifests/).

**Technical references:** AWS Lambda, S3, Glue, Athena, Step Functions, EventBridge Scheduler and CloudWatch official service documentation, linked in the [project reference list](docs/12_references.md).

**Explore the full report:** [Documentation index](docs/README.md) · [Business case](docs/01_business_case.md) · [Data sources](docs/02_data_sources.md) · [Architecture](docs/03_architecture.md) · [Implementation](docs/04_implementation.md) · [Data quality](docs/05_data_quality.md) · [KPIs](docs/06_kpis_and_results.md) · [Optimization](docs/07_optimization.md) · [Operations](docs/08_operations.md) · [Costs](docs/09_costs.md) · [Reproducibility](docs/10_reproducibility.md) · [Limitations](docs/11_limitations.md) · [References](docs/12_references.md)

---

*SkillGraph is an academic, source-backed decision-support prototype. Figures are from a fixed 29 November 2026 evidence snapshot, not a claim of a live dashboard or a comprehensive European labour-market survey.*

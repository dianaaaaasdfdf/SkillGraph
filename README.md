# SkillGraph — Connecting university courses with the job market

**Large Scale Data Architecture | Data Science in Business | Corvinus University of Budapest**

[Results](#results-24-december-2026) · [Architecture](#architecture) · [How to run](docs/04_implementation.md) · [Power BI](powerbi/README.md) · [AI assistance](docs/11_references.md#ai-assistance)

## Why I built SkillGraph

As a Data Science in Business student, I often see technologies in job advertisements and wonder whether we learn them in our degree. I wanted to make this comparison easier for students, programme directors and career services.

SkillGraph collects job advertisements, compares their skills with available university course materials and recommends workshops for skills that need further review. The university can use this information when planning courses and training.

| User | Benefit |
|---|---|
| Programme director | Decide which topics to review and where to allocate teaching hours. |
| Course coordinators | Check whether skills marked for review are already taught. |
| Career services | Plan workshops based on observed job demand. |
| Students | Understand which skills employers mention, especially for early-career roles. |

## Data sources

| Source | What I use | Collection schedule |
|---|---|---|
| Arbeitnow | Job descriptions and titles | Up to 5 API pages per run |
| EuroJobs.ai | Targeted jobs, skill tags, country and seniority | 3 searches, up to 100 ads each per run |
| Corvinus | Course materials and reviewed skill evidence | Public page checks and private S3 documents each run |
| ESCO | 13,939 reference skill concepts | Stored reference read each run; not refreshed automatically |

The job APIs and course checks are configured to run daily at 09:00 Europe/Berlin. Public syllabus checks returned no verified detailed PDFs in my tests, so I used authorised private course files as well. See [data sources](docs/02_sources.md).

## Architecture

```mermaid
flowchart LR
    S["EventBridge Scheduler"] --> W["Step Functions"]
    W --> L["Lambda: Python pipeline"]
    A["Job APIs"] --> L
    C["Course materials + ESCO"] --> L
    L --> F["S3 data and facts"]
    G["Glue Data Catalog"] -. "Table schema" .-> Q["Athena SQL"]
    F --> Q
    Q --> L
    L --> H["HTML + JSON reports"]
    H --> P["Power BI: manual import"]
    W -. "Execution monitoring" .-> M["CloudWatch"]
```

I am particularly interested in scaling SkillGraph beyond my own degree. That is why I chose Step Functions even though the current workflow has only one Lambda task. In the future, I would like to process several majors independently or in parallel and track their results separately.

The pipeline currently collects, cleans, matches and analyses data inside one Lambda function. S3 stores data; Glue describes the table; Athena queries it. See [architecture and AWS resources](docs/03_architecture.md).

## Results: 24 December 2026

These are the fixed results used in my presentation, not today's job market.

| Metric | Arbeitnow | EuroJobs.ai |
|---|---:|---:|
| Retrieved / unique records | 1,500 / 1,500 | 300 / 300 |
| Relevant ads | 54 | 300 |
| Ads with recognised skills | 54 (100%) | 263 (87.67%) |
| All job-skill links | 323 | 1,084 |
| Documented technology links | 109 / 229 (47.60%) | 510 / 1,084 (47.05%) |
| Technology links for review | 52.40% | 52.95% |
| Explicit early-career ads | 6 | 26 |
| Best workshop reach (12h cap, up to 2 workshops) | 29 / 54 (53.70%) | 147 / 300 (49.00%) |

I recommend reviewing tools such as dbt, Databricks and Spark with course coordinators. For EuroJobs, the best overall portfolio is **Lakehouse Engineering + Analytics Engineering** (9 hours, 147 ads). For early-career ads, Lakehouse Engineering + Cloud Data Warehouses reaches 8 of 26 ads (30.77%) in 8 hours.

These percentages measure documented skill links, not student knowledge. A missing match is a reason to review a subject, not proof it is not taught. Workshop reach means an ad contains at least one addressed review skill, not that a student qualifies for the job.

The two job sources are analysed separately. See [KPI formulas](docs/06_kpis_results.md), [workshop logic](docs/07_decision.md) and [Athena results](docs/12_athena_validation.md). The all-skill coverage comparison (Arbeitnow 172/323 = 53.25%; EuroJobs 510/1,084 = 47.05%) is different from the technology-only KPI above.

## What I tested

- Manual and one-time scheduled executions, including a deliberate failure to test error handling.
- A recurring daily schedule was enabled, but I have not verified consecutive daily runs.
- On 29 December, I added Machine Learning in Practice I as a ninth private course document through S3, then approved one skill without redeploying Lambda during onboarding.
- On 1 January 2027, a new manual run succeeded with 58 Arbeitnow candidates, 300 EuroJobs candidates, nine private documents and one approved skill addition. This is a separate live sample.
- The current repository has 22 offline unit tests. The original analytical snapshot is preserved.

See [execution evidence](docs/08_operations.md), [adding a course](docs/09_dynamic_curriculum.md) and [tests](tests/README.md).

## Explore the project

| I want to see... | Where to go |
|---|---|
| Main Python files | [Code map](src/README.md) |
| How to deploy and run it | [Implementation guide](docs/04_implementation.md) |
| SQL queries | [Athena validation](docs/12_athena_validation.md) |
| Final dashboards | [Power BI](powerbi/README.md) · [HTML dashboard](results/dashboard.html) |
| Actual results | [Results and CSV files](results/README.md) |
| Estimated AWS costs | [Cost breakdown](docs/09_costs.md) |
| All project documentation | [Documentation index](docs/README.md) |

## Limitations and future plans

I could not access detailed public syllabi in the tested checks, my job samples are limited and the two job boards use different skill information. I would like to collect data over a longer period, work with course coordinators to verify learning outcomes and extend the same pipeline to other degrees, such as International Business Economics.

The estimated AWS cost is about **$0.61 per month** under the stated assumptions; it is not an invoice. See [limitations and future plans](docs/10_limitations_rubric.md) and [costs](docs/09_costs.md).

## AI assistance

I used AI to help create the infrastructure script (`pilot.py`) instead of manually repeating AWS console steps, and to develop the course-document module (`sources.py`). I also used it to help debug errors, interpret results and improve my GitHub documentation. I ran the tests and reviewed the actual output in AWS. The pipeline uses deterministic rules and SQL, not an AI model at runtime.

[Full disclosure and real examples](docs/11_references.md#ai-assistance). The job data and curriculum evidence are real; fictional fixtures are used only in software tests, and workshop hours are planning assumptions.

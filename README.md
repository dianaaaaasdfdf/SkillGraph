# SkillGraph | Labour-market and curriculum intelligence

**Large Scale Data Architecture - final project | AWS serverless data engineering | December 2026**

SkillGraph helps university programme directors identify which technologies appear in current job advertisements, whether those technologies have documented curriculum evidence, and which short supplementary workshops could address the largest observed gaps under a limited teaching-hour budget. It is an evidence-based decision-support pipeline, not a curriculum accreditation system or job recommendation engine.

The final release, `v4-multisource-dashboard`, was successfully triggered by EventBridge Scheduler on 24 December 2026. A separate daily schedule was enabled for 09:00 Europe/Berlin. Actual public job API data from Arbeitnow and EuroJobs.ai were integrated with a pinned European Commission ESCO reference and Corvinus course evidence. A public syllabus discovery mechanism ran automatically, with an authorised private-document fallback where the university's documents were unavailable.

## Contents

1. [Business problem, stakeholders and decisions](docs/01_business_case.md)
2. [Data sources and acquisition](docs/02_sources.md)
3. [Architecture and data model](docs/03_architecture.md)
4. [Implementation and reproduction](docs/04_implementation.md)
5. [Data quality, validation and security](docs/05_quality.md)
6. [KPI definitions and actual findings](docs/06_kpis_results.md)
7. [Optimization and business recommendations](docs/07_decision.md)
8. [Scheduler, monitoring and execution evidence](docs/08_operations.md)
9. [AWS cost and scalability](docs/09_costs.md)
10. [Limitations, future development and rubric alignment](docs/10_limitations_rubric.md)
11. [References and GenAI disclosure](docs/11_references.md)

## Final results at a glance

| Actual metric | Arbeitnow | EuroJobs.ai |
|---|---:|---:|
| Retrieved records | 1,500 | 300 |
| Unique source records | 1,500 | 300 |
| Relevant title-filtered advertisements | 54 | 300 |
| Ads with a detected/mapped skill | 54 (100%) | 263 (87.67%) |
| All canonical ad-skill links | 323 | 1,084 |
| Technology links with documented curriculum evidence | 109 / 229 (47.60%) | 510 / 1,084 (47.05%) |
| Technology links needing review | 52.40% | 52.95% |
| Explicit early-career signals | 6 | 26 |
| Best workshop reach (12h cap; at most 2 workshops) | 29 / 54 (53.70%) | 147 / 300 (49.00%) |

These are separate bounded source samples with different skill acquisition methods. Percentages are not pooled or generalized to the entire labour market. "Documented" means a match to the selected, curated course evidence, not proof of mastery. "Review" is not proof that a skill is absent from the programme.

**What to do with these results:** retain Python and SQL as foundational skills; review curriculum evidence for dbt, Databricks and cloud/data engineering tooling; pilot a short workshop portfolio, particularly Lakehouse Engineering plus Cloud Data Warehouses for the EU-coded/early-career EuroJobs samples. Validate the recommendations with course coordinators before allocating teaching resources.

## Architecture

```mermaid
flowchart TD
    S[EventBridge Scheduler] --> W[Step Functions Standard]
    W --> L[AWS Lambda - RunPilot]
    A[Arbeitnow API] --> L
    B[EuroJobs.ai API] --> L
    C[Public Corvinus pages] --> L
    D[S3 authorised course files and curated evidence] --> L
    E[S3 ESCO reference] --> L
    L --> F[S3 versioned run snapshots and facts]
    F --> G[Glue Data Catalog]
    G --> Q[Athena SQL anti-joins]
    Q --> L
    L --> H[S3 dashboard and KPI report]
    W --> M[CloudWatch alarms]
```

All analytical processing currently runs sequentially in one Lambda Task. The diagram does not imply a separately deployed Lambda per logical step. See [architecture details](docs/03_architecture.md).

## Evidence and how to review

- [Open dashboard HTML](results/dashboard.html) - download and open locally in a browser; GitHub normally shows HTML source rather than rendering it.
- [Final aggregate JSON](results/final_report.json) - actual run; execution IDs removed for publication.
- [Execution history](results/execution_history.csv) - actual manual, failure and scheduled tests.
- [Source-specific KPI table](results/kpis.csv), [skill comparison](results/cross_source_demand.csv), [workshop scenarios](results/workshop_scenarios.csv), [skill co-occurrence](results/technology_cooccurrence.csv).
- [SQL actually executed](sql/02_unmatched_pairs_deployed.sql), [source code](src/) and [reference inputs](reference/).
- [Offline tests](tests/) and [data export provenance](results/source_exports_provenance.json).

## Repository layout

```text
README.md
docs/                  Detailed report and defence material
architecture/          Mermaid source of deployed architecture
src/                   Final deployed Python release and vendored PDF parser
sql/                   Executed SQL and labelled optional diagnostic queries
reference/             Pinned ESCO and curated curriculum metadata
results/               Actual final aggregate exports, dashboard and CSVs
  historical/          Earlier 29 November reported baseline, separate method
tests/                 Offline unit and evidence-consistency tests
.github/workflows/     Optional GitHub CI for repository checks
```

## Quick start (review without AWS)

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python tests/validate_evidence.py
```

The two commands passed locally while preparing this repository (15 unit tests and aggregate checks). They require Python 3.12-compatible code; no AWS credentials or internet calls. Tests use fictional small fixtures only; actual source data and recorded results are real. For AWS installation and reruns, read [the deployment guide](docs/04_implementation.md) first.

## Status

- **Verified:** live ingestion, bounded source-specific cleaning, curriculum material parsing, Athena/Python reconciliation, business analytics, workshop optimization, dashboard generation, three successful one-time scheduler triggers, controlled failure logging, daily schedule configured and enabled.
- **Not claimed:** uninterrupted multi-day lab operation, fully automatic access to Moodle/private syllabuses, complete coverage of all degrees or the European labour market, validated extraction accuracy, production-grade permissions or notification delivery.

The AWS account is an educational lab. Raw ads, private course documents and any credentials remain outside this GitHub-ready package. Before publication, confirm institutional/provider rules for use of the reference metadata and aggregate outputs. 

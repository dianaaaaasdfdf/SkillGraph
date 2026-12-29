# SkillGraph: Connecting university skills with the job market

**Large Scale Data Architecture - final project**  
Data Science in Business, Corvinus University of Budapest  
December 2026

## About the project

As a Data Science in Business student, I wanted to see how closely the skills we study match what employers are looking for. After reading job advertisements and course materials, I realised that comparing them manually would take a lot of time, especially as job requirements change.

I developed SkillGraph to make this comparison easier. It collects live job advertisements, identifies the skills mentioned, compares them with available course evidence and evaluates possible short workshops. The intended users are programme directors, course coordinators, students and career services.

The pipeline uses two job sources, automatically checks the university's public syllabus pages, processes available course documents and runs on a daily schedule.

## Project objectives

- Collect and clean live job advertisements automatically.
- Identify frequently mentioned skills and compare the results across two job sources.
- Check whether those skills are documented in the selected university courses.
- Analyse relevant job groups, including junior and internship advertisements.
- Compare workshop combinations within a limited teaching-hour budget.
- Run the process on a schedule and keep the results of each execution.

## Data used in the final version

| Source | Purpose |
|---|---|
| Arbeitnow | Job descriptions and skill extraction |
| EuroJobs.ai | Additional job advertisements, provider skill tags, country and seniority information |
| Corvinus University | Available course documents and selected course skill evidence |
| European Commission ESCO | A reference vocabulary containing 13,939 skill concepts |

The final results use real source data collected on 24 December 2026. The job samples are analysed separately because the two websites supply skills in different ways.

## Curriculum extensibility — 29 December 2026

A separate live AWS test added a ninth curriculum document through S3 registration, without modifying code or redeploying Lambda during onboarding. A subsequent scheduled test integrated one approved course-skill link. See [dynamic curriculum registration and validation](docs/09_dynamic_curriculum.md). The analytical results below remain the original 24 December snapshot.

## Main results

| Metric | Arbeitnow | EuroJobs.ai |
|---|---:|---:|
| Retrieved records | 1,500 | 300 |
| Unique source records | 1,500 | 300 |
| Relevant advertisements after title filtering | 54 | 300 |
| Advertisements with at least one identified skill | 54 (100%) | 263 (87.67%) |
| All job-skill links | 323 | 1,084 |
| Technology links with documented course evidence | 109 / 229 (47.60%) | 510 / 1,084 (47.05%) |
| Technology links requiring further review | 52.40% | 52.95% |
| Explicit junior, internship or entry-level indicators | 6 | 26 |
| Best workshop reach (12-hour limit, maximum two workshops) | 29 / 54 (53.70%) | 147 / 300 (49.00%) |

Python and SQL were among the most frequently mentioned skills in both samples. Several technologies, including dbt, Databricks and Apache Spark, also appeared regularly but did not have a documented match in the selected course evidence. I would therefore recommend reviewing whether these tools are already covered in more detail and considering them for supplementary workshops.

These percentages refer to documented technology matches, not the percentage of the programme covered. They do not measure employability. My additional Athena query covering all recognized skills found 172/323 (53.25%) for Arbeitnow and 510/1,084 (47.05%) for EuroJobs; it uses a different scope from the technology-only KPI.

## Pipeline architecture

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

EventBridge starts the Step Functions workflow, which invokes one Lambda function. The function collects and processes the data, stores it in S3, runs Athena SQL and generates the report. The diagram shows the main processing stages, all of which run inside the same Lambda task.

I tested three successful automatic scheduler triggers and one intentional failure. The daily schedule was enabled for 09:00 Europe/Berlin. The final scheduled workflow completed in approximately 62 seconds. These tests demonstrate that the pipeline can run without manually starting it; continuous multi-day operation was not tested in the learner lab.

## Documentation

1. [Business problem and stakeholders](docs/01_business_case.md)
2. [Data sources and collection](docs/02_sources.md)
3. [AWS architecture and data model](docs/03_architecture.md)
4. [Implementation and reproduction](docs/04_implementation.md)
5. [Data cleaning and quality checks](docs/05_quality.md)
6. [KPIs, findings and interpretation](docs/06_kpis_results.md)
7. [Workshop optimization and recommendations](docs/07_decision.md)
8. [Scheduler, monitoring and execution evidence](docs/08_operations.md)
9. [AWS costs and scalability](docs/09_costs.md)
10. [Limitations, future work and assessment requirements](docs/10_limitations_rubric.md)
11. [References and AI assistance](docs/11_references.md)
12. [Athena SQL analysis and screenshots](docs/12_athena_validation.md)

## Power BI report

I also built an interactive Power BI report from the saved AWS and Athena data. It includes four pages: labour-market overview, curriculum alignment, skill relationships and workshop optimization. [Download the PBIX report and see the model and refresh notes](powerbi/README.md). Power BI uses the recorded CSV snapshot; its refresh is not scheduled in Power BI Service.

## Results and evidence

After the final scheduled run, I also ran six SQL queries in Athena to check the counts, compare job demand, identify curriculum review priorities, find skill combinations and reproduce the workshop rankings. The SQL, actual console screenshots and downloadable result tables are included in [my Athena analysis](docs/12_athena_validation.md). These are separate checks of the same saved batch, not extra scheduled workflow stages.

- [HTML dashboard](results/dashboard.html) - download the file and open it in a browser to view the dashboard.
- [Final report](results/final_report.json) and [execution history](results/execution_history.csv).
- [KPI results](results/kpis.csv), [skill comparison](results/cross_source_demand.csv), [skill combinations](results/technology_cooccurrence.csv) and [workshop scenarios](results/workshop_scenarios.csv).
- [Scheduler configuration](results/scheduler_console_evidence.md), [run history](results/run_history.json) and [data export provenance](results/source_exports_provenance.json).
- [SQL queries](sql/README.md), [Python source files](src/) and [reference datasets](reference/README.md).

## Repository structure

| Folder | Contents |
|---|---|
| [docs/](docs/README.md) | Twelve chapters: business case, implementation, results and validation |
| [architecture/](architecture/README.md) | AWS pipeline diagram |
| [src/](src/README.md) | Python pipeline, deployment, analysis and reporting |
| [reference/](reference/README.md) | ESCO and course evidence used by the pipeline |
| [sql/](sql/README.md) | Deployed SQL and six manual Athena validation queries |
| [results/](results/README.md) | Report, dashboard, CSVs and execution history |
| [powerbi/](powerbi/README.md) | Interactive Power BI report and data model notes |
| [evidence/](evidence/README.md) | Athena console screenshots |
| [tests/](tests/README.md) | Software tests and result checks |
| [.github/workflows/](.github/workflows/) | Automated repository checks |

All implementation and analytical results here refer to the December 2026 project.

## Running the offline checks

The following commands can be run from the repository root without AWS credentials:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python tests/validate_evidence.py
```

All 15 unit tests and the result consistency checks passed when the final version was prepared. The unit tests use small fictional examples to test the software, while the actual business results come from live data.

The AWS setup and execution instructions are explained in the [implementation section](docs/04_implementation.md).

## AI assistance

[Details of AI assistance during the project](docs/11_references.md#ai-assistance).

## Conclusion

The main achievement of SkillGraph is that it connects data collection with the business decision itself. Rather than only listing popular tools, it also compares them with available curriculum evidence and evaluates how different workshop options may address the identified review areas.

The main limitation is access to complete university syllabuses. The pipeline automatically checks public pages and processes eight available authorised course documents, but some university files are unpublished or require authentication. A full Moodle integration would require permission from the university. The job-market analysis also uses limited samples and does not establish actual student competency or employment outcomes.

The next step would be to collect evidence over a longer period, work with course coordinators to verify more skill mappings and extend the same approach to other programmes.

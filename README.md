# SkillGraph | Labour-market intelligence for curriculum decisions

**Large Scale Data Architecture · Final project**  
Data Science in Business · Corvinus University of Budapest · December 2026

[![Offline repository validation](https://github.com/dianaaaaasdfdf/SkillGraph/actions/workflows/checks.yml/badge.svg)](https://github.com/dianaaaaasdfdf/SkillGraph/actions/workflows/checks.yml)

[Architecture](#architecture) · [Results](#analytical-results--24-december) · [Live validation](#live-validation--29-december) · [Power BI](powerbi/README.md) · [Implementation](docs/04_implementation.md) · [Full documentation](docs/README.md)

## What SkillGraph does

As a Data Science in Business student, I wanted to understand how university course content aligns with changing employer demand. SkillGraph turns live job advertisements and available curriculum evidence into actionable curriculum review priorities and budget-constrained workshop recommendations.

| Decision | How SkillGraph supports it |
|---|---|
| Which skills are employers requesting? | Demand rates, source comparisons and explicit early-career cohorts |
| Which skills should the programme review? | Matches between job-skill links and documented course evidence |
| Which skills tend to appear together? | Co-occurrence counts and Jaccard similarity |
| Which short workshops should be prioritized? | Exhaustive comparison of feasible single- and two-workshop portfolios under a teaching-hour budget |

The intended users are programme directors, course coordinators, students and career services.

## Analytical results — 24 December

These are the **recorded analytical snapshot**, not continuously refreshed market statistics.

| Metric | Arbeitnow | EuroJobs.ai |
|---|---:|---:|
| Retrieved / unique records | 1,500 / 1,500 | 300 / 300 |
| Relevant advertisements | 54 | 300 |
| Ads with at least one identified skill | 54 (100%) | 263 (87.67%) |
| All job-skill links | 323 | 1,084 |
| Documented technology links | 109 / 229 (47.60%) | 510 / 1,084 (47.05%) |
| Technology links requiring further review | 52.40% | 52.95% |
| Explicit early-career indicators | 6 | 26 |
| Best workshop reach, 12-hour budget, max 2 workshops | 29 / 54 (53.70%) | 147 / 300 (49.00%) |

**Decision implication:** review technologies such as dbt, Databricks and Apache Spark with curriculum owners. For the 26 explicit early-career EuroJobs advertisements, an eight-hour Lakehouse Engineering + Cloud Data Warehouses portfolio reaches **8 advertisements (30.77%)**; the six-hour scenario reaches the same number with different portfolio characteristics.

The coverage percentages describe documented links, not the percentage of the curriculum taught or student competency. No documented match is a review signal, not proof of absence. Workshop reach means ads with at least one addressed skill, not job eligibility. The sources use different extraction methods and are not pooled. See [KPI definitions and denominators](docs/06_kpis_results.md) and [optimization](docs/07_decision.md). The separate all-recognized-skill Athena comparison yielded 172/323 (53.25%) for Arbeitnow and 510/1,084 (47.05%) for EuroJobs; it is not the technology-only KPI.

## Architecture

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

The deployed AWS workflow has **one Lambda task** orchestrated by Step Functions. The processing stages are internal Python logic, not separate Lambda functions. Glue supplies the external table metadata; Athena queries S3 facts. Power BI uses the recorded CSV snapshot and does not have scheduled Power BI Service refresh.

| Source | Collection frequency and method |
|---|---|
| [Arbeitnow](docs/02_sources.md) | Daily schedule configured; up to 5 API pages per run; description-based skill rules |
| [EuroJobs.ai](docs/02_sources.md) | Daily schedule configured; 3 targeted searches, up to 100 ads each; mapped provider tags |
| Corvinus curriculum | 9 public subject pages checked per run; private registered documents parsed and hash-versioned |
| ESCO | Pinned English vocabulary (13,939 concepts) read from S3 each run; not independently refreshed daily |

Public detailed syllabus retrieval returned **zero verified PDFs** in the tested runs. Private authorised syllabus, introduction and course-requirement documents provide a fallback; no authentication is bypassed. [Data sources and quality](docs/02_sources.md) · [AWS services and data model](docs/03_architecture.md)

## Live validation — 29 December

The later tests extend the software without replacing the 24 December analytical snapshot.

| Test stage | Private course documents processed | Newly approved course-skill links | Outcome |
|---|---:|---:|---|
| Post-cleanup run | 8 | 0 | Success |
| Dynamic-registration upgrade | 8 | 0 | Success |
| New course uploaded and registered | 9 | 0 | Success |
| Reviewed skill approved | 9 | 1 | Success |

The new subject, **Machine Learning in Practice I**, was registered through private S3 configuration, processed and reviewed without changing Python or redeploying Lambda during onboarding. Machine Learning was approved; a Python mention in recommended literature was withheld.

```mermaid
flowchart LR
    A["Syllabus + course JSON"] --> B["S3 registration"]
    B --> C["Validate document and extract skills"]
    C --> D["Human review"]
    D --> E["SHA-256-bound approval"]
    E --> F["Next run integrates approved evidence"]
```

The workflow passed manual and one-time scheduled tests, including a deliberate failure on 24 December. A daily 09:00 Europe/Berlin schedule was enabled; consecutive daily operation was **not verified**. The original 24 December scheduled execution took about 62 seconds. See [validation and onboarding instructions](docs/09_dynamic_curriculum.md) and [operations evidence](docs/08_operations.md).

## Explore the deliverables

| Deliverable | Link |
|---|---|
| Interactive Power BI report | [PBIX and model / refresh notes](powerbi/README.md) |
| Original generated HTML dashboard | [Download and open locally](results/dashboard.html) |
| AWS report and exported results | [Final report](results/final_report.json) · [KPI CSV](results/kpis.csv) · [Cross-source demand](results/cross_source_demand.csv) · [Workshop scenarios](results/workshop_scenarios.csv) |
| SQL validation | [Six Athena queries, result tables and screenshots](docs/12_athena_validation.md) |
| Automation and failure isolation | [Execution history](results/execution_history.csv) · [Run history](results/run_history.json) · [Scheduler configuration](results/scheduler_console_evidence.md) |
| Final requirements and limitations | [Assessment evidence matrix](docs/10_limitations_rubric.md) |

## Reproduce the offline tests

From the repository root, using Python 3.12:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python tests/validate_evidence.py
```

There are **22 offline unit tests** (14 retained original tests and 8 dynamic-registration tests). The optional TXT inbox and its dedicated test were retired on 1 January 2027; a manual AWS run subsequently succeeded. The December 24 analytical snapshot remains the presentation baseline. They use fictional test fixtures; the analytical outputs use real recorded job data. The separate evidence validator checks the original exported results. These commands do not require AWS credentials. [Test documentation](tests/README.md) · [GitHub Actions](https://github.com/dianaaaaasdfdf/SkillGraph/actions)

For AWS setup, deployment and execution, follow [implementation and reproducibility](docs/04_implementation.md). For adding a new subject to an existing deployment, see [dynamic course registration](docs/09_dynamic_curriculum.md).

## Navigate the repository

| Folder | Contents |
|---|---|
| [docs/](docs/README.md) | Business case, architecture, data quality, methodology, operations, costs, validation and curriculum extension |
| [architecture/](architecture/README.md) | AWS and human-review data flow |
| [src/](src/README.md) | Python processing, deployment, source configuration and reporting |
| [reference/](reference/README.md) | ESCO and curated course evidence metadata |
| [sql/](sql/README.md) | Integrated fact table, deployed SQL and six manual Athena queries |
| [results/](results/README.md) | Original December 24 dashboard, reports, CSVs and execution history |
| [powerbi/](powerbi/README.md) | PBIX report and model notes |
| [evidence/](evidence/README.md) | Athena console screenshots |
| [tests/](tests/README.md) | Offline tests and consistency validation |

## Limitations and future development

- Course evidence is incomplete and requires human interpretation; private university documents remain outside public GitHub.
- The samples are not a representative census of the labour market, and keyword rules were not evaluated against an independently labelled test set.
- Multi-programme support (e.g. International Business) is a proposed extension: the AWS infrastructure is reusable, but programme-specific occupations, skills, workshops and metrics require adaptation.
- Longer observation, a more robust source catalogue, least-privilege roles and improved failure handling would be useful next steps.

[Costs and scalability](docs/09_costs.md) · [Full limitations](docs/10_limitations_rubric.md) · [References and AI assistance](docs/11_references.md)


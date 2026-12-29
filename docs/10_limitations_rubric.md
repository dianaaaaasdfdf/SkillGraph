# 10. Limitations, further development and project requirements

## Current limitations and how I would improve them

| Capability | Actual status | Remaining improvement |
|---|---|---|
| Automated live job acquisition | Two sources successfully retrieved and analyzed in scheduled run | Collect more pages within allowed rate limits and add more languages and graduate-focused sources |
| Daily recurrence | Enabled at 09:00 Europe/Berlin; successful one-time triggers on 24 and 29 December | Verify recurring daily executions and longer daily record; learner lab availability limits persistence |
| Public syllabus discovery | Automatic course page checks; 0 confirmed public syllabus PDFs | Observe valid publicly available document retrieval; maintain reliable programme catalogue |
| Private course content | 9 authorised documents parsed automatically after dynamic S3 registration; no redeployment during onboarding | Institution-authorised Moodle API or controlled publication integration |
| Multi-programme | Candidate code discovery trial on two official curricula; dynamic S3 registration tested for one programme | Programme-specific role dictionaries, versioned mappings and actual multi-programme KPI tests |
| Course evidence review | Selected course evidence and hash-based approval checks; one new course-skill link integrated on 29 December | Broader coordinator validation and independent learning-outcome evaluation |
| Labour-market completeness | Limited samples: 54 Arbeitnow and 300 EuroJobs relevant ads | Longer observation, geography/seniority strata, missing-tag review, better provider overlap detection |
| Automated analytics | Python KPIs, SQL reconciliation, scenarios and per-run HTML | Independent annotation validation, adequate sample sizes, automated tests on real downstream error cases |
| Failure handling | Per-run data isolation, injected failure, partial secondary status, alarms configured | Task retries, DLQ, delivery idempotency, alert delivery testing, latest-success pointer, least privilege |
| Data storage and scaling | Single Lambda, JSONL batch partitions, Glue catalog and Athena | Multi-stage parallel architecture with bounded resource use, Parquet, lifecycle and query cost quotas |

## How to interpret the results

- The pipeline identifies relevant titles and skill mentions using a defined set of rules. A skill appearing in an advertisement does not necessarily mean it is a mandatory job requirement. I have not validated the rules against an independently labelled dataset.
- The methods used by the two sources differ: Arbeitnow contains descriptions, whereas EuroJobs provides skill tags. The separately calculated results should not be combined into one market share.
- Available course evidence is incomplete. A missing documented match identifies a topic for curriculum review, not proof that the topic is absent from university teaching.
- Workshop reach shows how many advertisements mention at least one skill addressed by the proposed training. It does not show whether a student meets all the vacancy requirements or becomes more employable.
- A keyword found in an automatically processed course document may come from a prerequisite or lecturer biography rather than a learning outcome. Course coordinators still need to review the context.
- I used assumed durations and a two-workshop limit for the scenarios. Implementing the workshops would require checking available teaching staff, budgets, feedback and learning outcomes.

## Project requirements and evidence

| Assessment requirement | Evidence in this repository |
|---|---|
| Complexity (20): detailed business use case | Stakeholder decisions and value in [01](01_business_case.md) |
| Complexity: ingestion and transformation | Two job APIs, course retrieval, ESCO, validation, duplicate removal and PDF/Word/Markdown processing in [02](02_sources.md) and [05](05_quality.md) |
| Complexity: integration through SQL or Glue | Actual Glue catalog table and two Athena anti-joins reconciled to Python in [03](03_architecture.md), [SQL](../sql/README.md) |
| Complexity: KPIs and implementation | Explicit denominators, formulas, references, comparisons, segmentation, co-occurrence and optimization in [06](06_kpis_results.md), [07](07_decision.md) |
| Documentation (15) | Architecture/README, source-code map, execution procedure, results, costs, privacy, limitations, citations, exported dashboard |
| Repeatability | Successful one-time scheduler tests on 24 and 29 December, controlled failed execution, daily schedule configured and enabled; [08](08_operations.md), [dynamic validation](09_dynamic_curriculum.md) |
| Presentation and responses (15) | The architecture, evidence, methodology, costs and main findings provide the basis for the eight-minute presentation and discussion. |
| Synthetic data disclosure | Actual analytical inputs are real; small fictional unit-test fixtures and hypothetical workshop inputs documented in [11](11_references.md). |

## Conclusion and future development

Building this project helped me understand how a complete data pipeline connects technical processing with business analysis. The pipeline combines two live job sources, scheduled execution, automatic course-document checks, skill-group analysis and a workshop decision model.

The main priorities for future work are obtaining authorised access to current course materials, validating the skill extraction with course coordinators and independently labelled examples, and collecting a longer history of daily job data. I would also add more early-career sources, improve the programme registry to support other degrees and separate the workflow into smaller tasks as the data volume grows.

My goal is to make the analysis useful to programme directors and career services while being clear about what can and cannot be concluded from the available data.

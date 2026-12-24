# 10. Limitations, next steps and grading alignment

## Actual versus future state

| Capability | Actual status | Remaining improvement |
|---|---|---|
| Automated live job acquisition | Two sources successfully retrieved and analyzed in scheduled run | All pages with documented rate limits, additional languages and graduate-rich sources where permitted |
| Daily recurrence | Enabled at 09:00 Europe/Berlin; three successful one-time triggers | Demonstrate a second calendar day and a longer daily record; learner lab availability limits persistence |
| Public syllabus discovery | Automatic source checks actually ran; 0 confirmed public syllabus PDFs | Observe valid publicly available document retrieval; maintain reliable programme catalogue |
| Private course content | 8 existing authorised documents parsed automatically from S3 | Institution-authorised Moodle API/controlled publication integration for new or changed files |
| Multi-programme | Candidate code discovery trial on two official curricula | Automated registry maintenance, programme-specific role dictionaries, versioned mappings and actual KPI tests |
| Evidence governance | Curated input baseline, extracted candidates and hash approvals; no new approvals observed | Coordinator validation and real approval process; independent learning-outcome evaluation |
| Labour-market completeness | Bounded source samples, 54/300 title-filtered ads | Longer observation, geography/seniority strata, missing-tag review, better provider overlap detection |
| Automated analytics | Python KPIs, SQL reconciliation, scenarios and per-run HTML | Independent annotation validation, adequate sample sizes, automated tests on real downstream error cases |
| Resilience | Per-run data isolation, injected failure, partial secondary status, alarms configured | Task retries, DLQ, delivery idempotency, alert delivery testing, latest-success pointer, least privilege |
| Data/storage scalability | Single Lambda, JSONL batch partitions, Glue catalog and Athena | Multi-stage parallel architecture with bounded resource use, Parquet, lifecycle and query cost quotas |

## Interpretation guardrails

- Title filtering and rule-based skill matching are not a validated classifier; mention frequency is not a mandatory requirement.
- Primary descriptions vs secondary provider tags differ. Do not combine their counts as an unbiased market or compute a pooled share.
- Programme evidence is partial. A missing documented match is a review candidate only.
- Optimizer reach is the count of ads with at least one potentially addressed gap, not all requirements met, qualifications gained or employability increase.
- The eight document excerpts are automatically extracted but not equivalent to learning outcomes; staff references and prerequisites can create spurious matches.
- Workshop hours and max two options are judgement assumptions. A real decision needs staffing, cost, student feedback and validated learning outcomes.
- The November baseline was based on a different cohort/method; retain it as history, not a statistical pre/post evaluation.

## Rubric alignment (not a grade estimate)

| Assessment requirement | Evidence in this repository |
|---|---|
| Complexity (20): detailed business use case | Stakeholder decisions and value in [01](01_business_case.md) |
| Complexity: ingestion and transformation | Two API calls strategies, course retrieval, ESCO, schema/dedup/quality gates, PDF/Word/Markdown, source-specific fields in [02](02_sources.md) and [05](05_quality.md) |
| Complexity: integration through SQL or Glue | Actual Glue catalog table and two Athena anti-joins reconciled to Python in [03](03_architecture.md), [SQL](../sql/README.md) |
| Complexity: KPIs and implementation | Explicit denominators, formulas, references, comparisons, segmentation, co-occurrence and optimization in [06](06_kpis_results.md), [07](07_decision.md) |
| Documentation (15) | Architecture/README, source-code map, execution procedure, results, costs, privacy, limitations, citations, exported dashboard |
| Repeatability | Three independently observed scheduler success cases, controlled failed execution, daily schedule configured and enabled; [08](08_operations.md) |
| Presentation + responses (15) | Use the actual evidence, explain every code path and distinguish demonstrated vs planned. Prepare an eight-minute presentation and practise answering methodology and cost questions. |
| Synthetic data disclosure | Actual analytical inputs are real; small fictional unit-test fixtures and hypothetical workshop inputs documented in [11](11_references.md). |

## Submission checklist

- Create/update your own GitHub repository; upload **contents** of this folder rather than the ZIP alone.
- Confirm references, code and aggregate outputs are permitted for sharing. Keep original private documents, API raw descriptions, credentials and original account IDs out of GitHub.
- Read README rendered on GitHub, click relative links and open the dashboard locally.
- Add the two instructors as repository collaborators as required by the assignment; verify correct GitHub accounts / invited email before inviting.
- Prepare the final 8-minute slideshow in your own words, with an architecture diagram, actual scheduler evidence, business insights, cost estimate, limitations and conclusion. Upload the final slides to Moodle.
- Demonstrate understanding of ingestion, deduplication, canonical skill mapping, SQL join, workshop options, schedule target/roles, and limitations; do not memorize only the slides.
- Keep source ZIP and private AWS evidence separately so you can show the professor if authorised.

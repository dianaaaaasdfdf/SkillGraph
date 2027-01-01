# 10. Limitations and future development

I see SkillGraph as a pilot, not a finished university-wide system. The first step was to make the pipeline work for my own degree. I would like to improve it in three main areas.

| Area | Current limitation | What I would do next |
|---|---|---|
| Course information | The public checks did not return valid detailed syllabi. Some private documents are introductions or course requirements rather than complete syllabi. | Obtain authorised, up-to-date course syllabi and ask coordinators to confirm which skills are actually taught. |
| Job-market information | The December sample has only 54 Arbeitnow and 300 EuroJobs relevant ads, including 26 explicit early-career EuroJobs ads. | Collect more ads over time, add graduate-focused sources, and check country, seniority and skill-tag quality. |
| Other university programmes | The deployed analysis is for Data Science in Business only. | Add other programmes with their own course lists, job searches, skill rules and workshop options. |

## Why I want to scale the project

I am interested in extending SkillGraph to other majors, such as International Business Economics. The same AWS infrastructure could run separate analyses for each programme. I would change the job searches, course registrations, relevant skills and workshop catalogue for each one.

This is why I included Step Functions. Currently it starts one Lambda task. If the project grows, I could split the workflow into smaller tasks or process different programmes in parallel. I could also add retries and handle failures for individual tasks. These features are future developments, not part of the current deployment.

## What the results do not tell us

- A skill mention in a job advertisement may not be a mandatory requirement.
- A skill mention in a syllabus may be a prerequisite or a reading reference. It does not always mean that it is taught.
- Missing course evidence is a review signal, not proof that the university does not teach a topic.
- Workshop reach measures ads with at least one addressed skill. It does not measure employment or student proficiency.
- The two job sources are not directly equivalent, so I do not combine them into one market share.
- I have not measured extraction precision and recall using an independently labelled dataset. The workshop durations are planning assumptions.

## Other technical improvements

I enabled a daily schedule and verified one-time scheduled executions, but not consecutive daily runs. I would test longer operation, add task-level retries and alert notifications, restrict permissions to what each service needs, and review data retention and storage formats if the data grows. My AWS Academy lab has limited availability.

## Project requirements and evidence

| Requirement | Where I demonstrate it |
|---|---|
| Business case and stakeholders | [Business case](01_business_case.md) |
| API collection, cleaning and transformation | [Data sources](02_sources.md) and [quality](05_quality.md) |
| SQL or Glue integration | [Architecture](03_architecture.md) and [Athena queries](12_athena_validation.md) |
| KPIs and implementation | [KPI formulas](06_kpis_results.md) and [workshop optimization](07_decision.md) |
| Repeatability and failures | [Execution evidence](08_operations.md) and [course registration](09_dynamic_curriculum.md) |
| Costs and documentation | [Costs](09_costs.md), [code map](../src/README.md), [results](../results/README.md) |
| AI and data disclosure | [References and AI assistance](11_references.md) |

My goal is to support university decisions with evidence, not automatically decide what should be taught.

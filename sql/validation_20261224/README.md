# SQL validation queries

I ran these six queries in Athena after the final scheduled execution of SkillGraph on 24 December 2026.

1. [Validate the integrated fact table](01_integrated_data_validation.sql)
2. [Compare skill demand](02_cross_source_skill_demand.sql)
3. [Calculate curriculum alignment](03_curriculum_alignment.sql)
4. [Identify curriculum review priorities](04_curriculum_review_priorities.sql)
5. [Find skill combinations](05_skill_cooccurrence.sql)
6. [Reproduce workshop recommendations](06_workshop_optimization.sql)

Select the `skillgraph_db` database and fill in the saved batch ID in place of `<BATCH>`. The original SQL uses snapshot-specific denominators of 54 Arbeitnow and 300 EuroJobs advertisements. For a different run, replace them with that run's candidate counts.

[Business interpretation and screenshots](../../docs/12_athena_validation.md) | [Result CSVs](../../results/athena_validation/)

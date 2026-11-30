# Results and reproducibility

Result tables in this folder are **transcriptions of the author's AWS Athena and Lambda outputs** shared in the project conversation, rather than downloaded originals from AWS. Their cohort, date and intended use are recorded below. Keep the original AWS screenshots/query execution IDs and export the real Athena CSV outputs before final submission.

## Latest 29 November 2026 cohort (115 preliminary candidate jobs)

- `skill_demand_ranking_115jobs_20261129.csv`: 35 observed skill names with demand and curriculum evidence status.
- `optimization_both_objectives_115jobs_20261129.csv`: ten optimizer results (five budget caps and two objectives), computed using the refreshed job–skill relationships.
- `optimization_both_objectives_115jobs_20261129.provenance.md`: source, population, interpretation and reproducibility notes.
- `current_cohort_20261129_athena_aggregate.json`: 115 candidates, 112 with skills, 680 job–skill links, 35 observed skill types, 18 course–skill links and 7 courses; job-ID integrity additionally passed with zero orphaned or duplicate links.

## Historical 106-job cohort — do not mix with current measurements

- `review_priorities_top15_106jobs.csv`: earlier review priorities.
- `optimization_budget_skill_links.csv`: earlier MAX_LINKS five-budget results.
- `optimization_budget_job_reach.csv`: earlier MAX_JOBS five-budget results.
- `optimization_plan_depth_12h.csv`: earlier 12-hour plan depth comparison.
- `recorded_live_run_20261128T232012Z.json`: 28 November run transcript summary; not the original AWS S3 artifact.

## Remaining AWS evidence

Export a dated Parquet skill-comparison snapshot, a matching optimizer snapshot, the last Lambda run report, Step Functions task outputs/execution ARN and actual Athena CSVs. The old 37-row Parquet table remains historical; **do not report it as the latest 115-job snapshot**.

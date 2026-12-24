# AWS console evidence

## December 2026

After the scheduled multi-source pipeline completed, I ran six additional SQL queries in Athena to check the reported results. I saved the actual result screenshots in [athena/](athena/). Each query, its result CSV and my interpretation are linked in [the Athena analysis](../docs/12_athena_validation.md). The first and third result CSVs were transcribed from the screenshots; the other four are original Athena exports.

For automation evidence, see [scheduler configuration and tested executions](../docs/08_operations.md), [execution history](../results/execution_history.csv) and [run history](../results/run_history.json).

## November 2026

These earlier screenshots show the original implementation. Account identifiers and user headers were removed from the images.

- [Step Functions successful execution](screenshots/step_functions_final_run.png)
- [Step Functions monitoring](screenshots/step_functions_monitoring.png)
- [Glue Data Catalog tables](screenshots/glue_catalog_tables.png)

I kept these to show the development of the project, but the December results are the final version.

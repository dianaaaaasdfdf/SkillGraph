# Athena SQL queries

I used Athena to compare the skills found in job advertisements with the skills matched to the selected course evidence. The first two files below reproduce the table definition and join from the deployed pipeline. The older optional inspection queries were not separate stages of the final live run. After that run, I executed six additional queries manually using the saved batch. They are in [validation_20261224/](validation_20261224/) with [the actual results and interpretation](../docs/12_athena_validation.md).

| Query | Purpose |
|---|---|
| [01_create_facts.sql](01_create_facts.sql) | Register the external table in the Glue Data Catalog |
| [02_unmatched_pairs_deployed.sql](02_unmatched_pairs_deployed.sql) | Find the job-skill pairs without a documented course match |
| [03_source_skill_demand_optional.sql](03_source_skill_demand_optional.sql) | Inspect source-specific skill counts |
| [04_coverage_optional.sql](04_coverage_optional.sql) | Inspect documented and unmatched links across all canonical skills (not only technologies) |

For the six additional queries, I used the 54 and 300 candidate counts from the final report where a denominator was needed. For a different batch, use that batch's counts.

To run the queries, select database `skillgraph_db` in Athena and replace `<BATCH>` with the actual batch identifier found in your authorised S3 run folder. The table stores one record per job-skill or course-skill association, rather than one row per advertisement. Batch filtering is required because the table uses injected partition projection.

The actual join runs once for Arbeitnow (`job`) and once for EuroJobs (`secondary_job`). The results are kept separate because their data collection methods differ. In the final execution, each SELECT scanned 240,150 bytes. The Lambda function also calculates the unmatched pairs using Python sets and verifies that the two methods return identical results. A failed comparison is recorded as an error instead of being treated as a valid result.

See [architecture and data model](../docs/03_architecture.md) for how the table fits into the pipeline.

## November SQL scripts

The other numbered files in this folder are from the earlier Glue tables and 115-advertisement snapshot. Their [execution order](00_execution_order.md) is documented separately. They do not form part of the current scheduled analysis. The six [December validation queries](validation_20261224/) use the final integrated fact table and are the best place to start when checking the final results.

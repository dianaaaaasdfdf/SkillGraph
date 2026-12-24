# Athena SQL queries

I used Athena to compare the skills found in job advertisements with the selected course evidence. The two SQL files below reproduce the table definition and join used by the pipeline.

| Query | Purpose |
|---|---|
| [01_create_facts.sql](01_create_facts.sql) | Register the external table in the Glue Data Catalog |
| [02_unmatched_pairs_deployed.sql](02_unmatched_pairs_deployed.sql) | Find job-skill pairs without a documented course match |

After the scheduled run, I executed six [additional SQL queries](validation_20261224/) to check the saved data. Their actual results, screenshots and interpretation are in the [Athena analysis](../docs/12_athena_validation.md).

Select database `skillgraph_db` and replace `<BATCH>` with the authorised S3 batch identifier. Where a query uses fixed denominators, 54 Arbeitnow and 300 EuroJobs advertisements refer to the 24 December snapshot only.

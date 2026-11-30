# Athena SQL

The queries in this directory were developed and run in Amazon Athena (Trino/Presto SQL). Some historical scripts include a **CREATE VIEW** followed by an analysis **SELECT**; Athena's console runs **one statement at a time**. Use [`00_execution_order.md`](00_execution_order.md) to choose which block to run.

For a fresh account, verify the Glue table names before executing any views. Set the Athena query-result bucket, and edit hardcoded bucket/table references as described in the [reproducibility guide](../docs/10_reproducibility.md).

Do not rerun `CREATE TABLE AS SELECT` into an S3 path already used by a previous snapshot. Use a unique table name **and empty S3 prefix** for each new dated snapshot.

The dated results under [`results/`](../results/) are the verified 29 November 2026 cohort. Re-running these queries on current API data will produce different job counts and possibly a different optimal plan.

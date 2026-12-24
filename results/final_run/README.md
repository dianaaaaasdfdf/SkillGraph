# Final AWS workflow execution evidence — 29 November 2026

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../README.md).


**Verified:** The project author supplied the full final Step Functions execution output with both business-result Lambda payloads. The following GitHub-safe files preserve the observed values, with AWS SDK headers and account identifiers omitted:

- `workflow_execution_summary_20261129.json`: success status, UTC timing, 12.734-second duration, four observed state transitions and workflow input.
- `step_functions_ingestion_payload_20261129.json`: ingestion run ID, 1,464 API records, incremental counters, 3,026 retained jobs and 115 preliminary candidates.
- `step_functions_extraction_payload_20261129.json`: extraction run ID, 115 candidates, 112 jobs with detected skills, 680 job–skill links and 18 course links.
- `snapshot_manifest_20261129.json`: two separately verified Parquet tables; creation query IDs and exact UTC timestamps remain uncollected.

**Evidence provenance:** The files above are transcribed and reduced from the project author's Step Functions console output, not full copies of S3 run report objects. The S3 quality report and Athena CTAS query IDs may be added later. Do not mislabel this folder as a direct account export.

See [`docs/23_final_end_to_end_execution.md`](../../docs/appendix/final_execution.md) for the narrative evidence and limitations.

- `lambda_billing_measurements_20261129.json`: sanitized paired CloudWatch REPORT observations and a conditional 30-run/month estimate; this is **not** an AWS invoice.

## Bucket inventory (29 November 2026)

[`s3_storage_inventory_20261129.json`](s3_storage_inventory_20261129.json) records the 143-object, 175,361,034-byte result of `aws s3 ls --recursive --summarize` and the assumptions behind the storage-only cost scenario. This is a point-in-time measurement, not a verified invoice.

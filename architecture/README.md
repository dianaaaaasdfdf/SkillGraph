# Architecture diagrams

## Final December version

The [current pipeline diagram](pipeline.mmd) describes the two-source AWS implementation tested on 24 December 2026.

- EventBridge starts the Step Functions workflow at the configured daily time.
- The workflow invokes one Lambda task, `RunPilot`.
- Lambda collects both job sources, processes the available course evidence, writes S3 snapshots, queries Athena and generates the report.
- CloudWatch monitors workflow execution metrics.

The same current architecture is shown in the [main README](../README.md) and explained in [Architecture and data model](../docs/03_architecture.md). The scheduler was enabled, and three one-time scheduled executions succeeded.

## November version

The files below describe my earlier implementation, which had two Lambda tasks and a disabled scheduled recurrence. They are retained for comparison, not as diagrams of the final deployment.

- `skillgraph_architecture.mmd`, `skillgraph_architecture_detailed.mmd`
- `skillgraph_architecture.dot`, `skillgraph_architecture.svg`
- `skillgraph_architecture.png`, `skillgraph_architecture_original_detailed.png`

# AWS architecture

The [pipeline diagram](pipeline.mmd) describes SkillGraph's AWS implementation.

- EventBridge starts a Step Functions Standard workflow at 09:00 Europe/Berlin.
- The workflow invokes one Lambda task called `RunPilot`.
- Lambda collects both job sources, processes the available course evidence, writes S3 snapshots, queries Athena and generates the report.
- CloudWatch monitors workflow execution metrics.

The December 29 extension adds private S3 course registration and hash-bound human approval without adding another Lambda task. Power BI consumes the recorded report via manual export/import. See [dynamic curriculum registration](../docs/09_dynamic_curriculum.md).

The same architecture is rendered in the [main README](../README.md). See [architecture and data model](../docs/03_architecture.md) and [scheduler and execution results](../docs/08_operations.md).

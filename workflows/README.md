# Step Functions workflow definitions — deployment evidence

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../docs/08_operations.md).


## Deployed configuration (export reviewed 29 November 2026)

[`state_machine_deployed_REDACTED.asl.json`](state_machine_deployed_REDACTED.asl.json) is derived from the **actual uploaded AWS Step Functions export**, with only the AWS account ID replaced by the AWS documentation-style example `123456789012`. The user retains the unredacted export privately as `skillgraph-workflow.asl.json`. **Replace the placeholder account ID** and confirm Lambda ARNs/permissions before re-deploying. The redacted copy is intended for GitHub and is not an untouched exact-byte export.

Its two actual states are `IngestJobs` and `ExtractSkills`; it uses `JSONPath`, synchronous Lambda service integrations, passes `$.ingestion_event` to ingestion, and retains both results with `ResultPath`. It does not create, deploy, enable, or invoke EventBridge Scheduler. The original workflow comment says *replay test*, even though the payload can now select live or replay mode; this is cosmetic legacy text.

## Proposed hardening — NOT deployed

[`state_machine_guarded_PROPOSAL_NOT_DEPLOYED.asl.json`](state_machine_guarded_PROPOSAL_NOT_DEPLOYED.asl.json) adds Choice checks for application-level statuses (`$.ingestion.Payload.statusCode` and `$.extraction.Payload.status`). This is a **design proposal only** and does not reflect a tested AWS resource. It is not necessary to reproduce the observed green two-Lambda execution, and should not be substituted for the deployed configuration without a separate test.

The older [`state_machine_template.asl.json`](state_machine_template.asl.json) is a general example and not deployment evidence. For exact flow interpretation see [`docs/22_deployed_workflow_audit.md`](../docs/appendix/workflow_audit.md).

# Step Functions workflows

## Final December implementation

The final workflow is `skillgraph-pilot-v4`, a Standard state machine created by [pilot.py](../src/pilot.py). The deployed definition contains one Task state, `RunPilot`, which invokes the Lambda function directly and has a 615-second timeout. The Lambda timeout is 600 seconds. The daily scheduler is enabled at 09:00 Europe/Berlin; three one-time scheduled executions succeeded in the lab.

The definition is constructed in the deployment script; the JSON exports below are from my earlier November workflow. See [automation and execution evidence](../docs/08_operations.md) for the actual December results.

## November project history

## Deployed configuration (export reviewed 29 November 2026)

[`state_machine_deployed_REDACTED.asl.json`](state_machine_deployed_REDACTED.asl.json) is derived from the **actual uploaded AWS Step Functions export**, with only the AWS account ID replaced by the AWS documentation-style example `123456789012`. I retained the unredacted export privately as `skillgraph-workflow.asl.json`. **Replace the placeholder account ID** and confirm Lambda ARNs/permissions before re-deploying. The redacted copy is intended for GitHub and is not an untouched exact-byte export.

Its two actual states are `IngestJobs` and `ExtractSkills`; it uses `JSONPath`, synchronous Lambda service integrations, passes `$.ingestion_event` to ingestion, and retains both results with `ResultPath`. It does not create, deploy, enable, or invoke EventBridge Scheduler. The original workflow comment says *replay test*, even though the payload can now select live or replay mode; this is cosmetic legacy text.

## Proposed hardening - NOT deployed

[`state_machine_guarded_PROPOSAL_NOT_DEPLOYED.asl.json`](state_machine_guarded_PROPOSAL_NOT_DEPLOYED.asl.json) adds Choice checks for application-level statuses (`$.ingestion.Payload.statusCode` and `$.extraction.Payload.status`). This is a **design proposal only** and does not reflect a tested AWS resource. It is not necessary to reproduce the observed green two-Lambda execution, and should not be substituted for the deployed configuration without a separate test.

The older [`state_machine_template.asl.json`](state_machine_template.asl.json) is a general example and not deployment evidence. For exact flow interpretation see [November deployed workflow audit](../docs/appendix/workflow_audit.md).

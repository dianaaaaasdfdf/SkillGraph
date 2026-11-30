# 08 — Automation, monitoring and safe operations

## Execution design

A Standard Step Functions state machine named `skillgraph-workflow` has two sequential tasks:

1. `IngestJobs`: invokes `skillgraph-pipeline` with an `ingestion_event` such as `{ "mode": "live" }`.
2. `ExtractSkills`: invokes `skillgraph-skill-extractor` with an empty JSON payload.

Earlier manual executions succeeded, and the **29 November 2026 post-patch Step Functions execution showed both `IngestJobs` and `ExtractSkills` succeeded**. A subsequent Athena query observed 115 candidates and 680 job–skill links. The exported workflow definition has now been reviewed (see [22 — Deployed workflow audit](appendix/workflow_audit.md)); both Task business-result payloads, their run IDs and the 12.734-second execution duration were subsequently supplied and saved in [23 — Final execution evidence](appendix/final_execution.md). The detailed S3 extractor quality report still needs separate export.

An EventBridge Scheduler resource named `skillgraph-daily-pipeline` is configured for daily 09:00 Europe/Berlin (same local clock as Budapest). **The schedule is disabled**. An AWS Academy permission role `LabRole` was used successfully to create the state machine and schedule; creating new IAM roles was not permitted in the lab.

## Single-writer safeguard

The ingestion Lambda acquires the temporary object `locks/skillgraph_ingestion_live.lock` by attempting a conditional S3 `PutObject` with `IfNoneMatch='*'`. A second concurrent live invocation should fail at lock acquisition rather than proceed into a read–modify–write update. Successful completion releases the lock via S3 deletion, including from the exception-handling `finally` path.

The AWS live log from 28 November 2026 at 23:20 UTC explicitly showed both `LIVE INGESTION LOCK ACQUIRED` and `LIVE INGESTION LOCK RELEASED`. This **confirms the normal lock lifecycle**, but does not replace a deliberate two-writer conflict test. An unexpected timeout can leave a stale lock; the current code does not have automatic lease expiration or fencing tokens. Operators must verify that no live run is active before manually clearing a stale lock.

### Lock recovery procedure

1. Check Step Functions and Lambda execution histories for running or timed-out ingestion.
2. Inspect the lock object's creation time and owner in S3.
3. If an active ingestion exists, do not delete the lock.
4. If all live ingestions are confirmed stopped, an authorized operator may delete the stale lock object.
5. Run one controlled live test and compare the run report with the master.

**Do not blindly delete a lock because the pipeline appears slow.** A still-running Lambda could continue writing after the lock was removed.

## Replay operations

Replay test event:

```json
{
  "mode": "replay",
  "raw_key": "raw/jobs/batch_20261124_193006_415632.json"
}
```

The deployed patch returned `persisted_live_outputs: false` and logs stating that the production master and candidate/analytics outputs were unchanged. In replay mode, `updated_jobs` is a *simulated comparison* against current master state; no production write occurs except for the run report.

A Step Functions replay run still executes the extractor against its normal latest production analytical input; it is not an end-to-end isolated replay of the historical batch. Full historical reprocessing would require versioned run-specific paths for both Lambdas.

## CloudWatch monitoring

- Lambda logs contain per-run counters and errors.
- Step Functions previously reported two successful executions, zero failed executions and four state transitions during manual tests.
- CloudWatch alarm `skillgraph-workflow-failed` is configured for `AWS/States:ExecutionsFailed`, statistic **Sum**, five-minute period, threshold ≥1 and `1 out of 1` evaluation; missing data does not breach.
- Alarm was created **without an SNS/email action**. It can show failure states in CloudWatch but currently does not send proactive notifications. `Insufficient data` can occur when the failure metric has not emitted a datapoint.

## Final validation before enabling scheduling

- [x] Export and review the actual state-machine definition; document its task error propagation and absence of explicit business-status Choice checks.
- [x] Execute live end-to-end Step Functions with the patched Lambda; both task nodes showed succeeded on 29 November.
- [x] Export the *task business-result outputs* and verify each application status and run ID.
- [ ] Download the standalone S3 extractor quality report for manual precision review.
- [ ] Perform a controlled concurrency-conflict test or explicitly report it as untested.
- [ ] Confirm Scheduler can invoke the state machine using the selected role; creating the schedule alone does not prove delivery.
- [ ] Define a recovery policy for stale locks and failed runs.
- [ ] Consider a notification action or documented manual review schedule.
- [ ] Only then evaluate enabling the daily schedule within AWS Academy budget and lab constraints.

The project can be submitted as a tested prototype without presenting unattended scheduling as fully operational. Transparent operational status is more credible than claiming automation that has not been verified.

## Error propagation and consistency boundary (verification note)

AWS documentation states that an exception raised within a Lambda function invoked through Step Functions service integration fails that Task. The two deployed functions raise uncaught exceptions on most failure paths. However, a `StatusCode: 200` in the **Lambda invocation metadata** means the service returned a response, not necessarily that business processing succeeded. Verify `$.ingestion.Payload.statusCode` and `$.extraction.Payload.status` in the execution output and consider explicit Choice guards if the functions later start returning business errors without raising exceptions.

The ingestion lock protects the shared **jobs master during live ingestion**, not the entire multi-step workflow or the `latest` extractor files. Two workflows could still overlap in their extraction phase, and latest files could correspond to different ingestion run times. The project therefore records source run IDs and freezes dated analytical snapshots for reporting. The disabled schedule should remain disabled until unattended-operation permission and error-recovery conditions have been checked. [Official Step Functions Lambda integration documentation](https://docs.aws.amazon.com/step-functions/latest/dg/connect-lambda.html).

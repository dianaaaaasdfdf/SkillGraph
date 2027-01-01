# 8. Automation, execution evidence and operations

## Scheduler configuration

| Configuration | Value |
|---|---|
| Region | us-east-1 |
| Daily schedule | skillgraph-pilot-v4-daily |
| Status | ENABLED, verified via AWS CLI on 24 December 2026 |
| Schedule | cron(0 9 * * ? *) |
| Timezone | Europe/Berlin; 09:00 local time, daylight saving handled by Scheduler |
| Target | AWS Step Functions StartExecution on skillgraph-pilot-v4 |
| Execution role | LabRole (learner lab) |
| Flexible time | OFF |
| Retry policy | 1 maximum target delivery retry, 120s maximum event age |
| Test schedules | One-time UTC schedule(s), auto-delete after completion |

I configured EventBridge to start the Step Functions workflow each day at 09:00 Europe/Berlin. The input includes the trigger name, scheduled timestamp and scheduler execution ID. In this way, the user does not need to start CloudShell, download vacancy data, run SQL or generate the dashboard manually.

To test the automation within the learner lab session, I used three one-time schedules. All three succeeded. I enabled the daily recurrence as well, but I have not observed execution across multiple calendar days because of the lab's limited availability.

## Recorded executions

The following table summarises the executions I tested on 24 December 2026. I used the stored S3 run records and Step Functions timestamps to reconstruct the results. Times are shown in UTC (one hour behind Europe/Berlin on that date).

| Run | Scheduled time | Lambda started | Finished | Outcome | Evidence |
|---|---|---|---|---|---|
| 1 Manual | - | 16:17:32 | 16:18:08 | SUCCEEDED | 51 candidates, 304 links |
| 2 Controlled failure | - | 16:21:31 | 16:21:31 | FAILED | Injected ValueError; prior run intact |
| 3 Scheduler test | 16:24:12 | 16:24:25 | 16:24:56 | SUCCEEDED | 50 candidates, 300 links |
| 4 Scheduler + analytics upgrade | 16:37:12 | 16:37:51 | 16:38:23 | SUCCEEDED | 50 candidates, 300 links, dashboard |
| 5 Scheduler + multi-source upgrade | 16:59:44 | 16:59:47 | 17:00:47 | SUCCEEDED | 54 primary ads, 300 secondary ads, final dashboard |

The final multi-source workflow started at 16:59:46.086 UTC and finished at 17:00:47.860 UTC, taking **61.774 seconds** in Step Functions. The Lambda handler took **60.530 seconds** according to its start and finish metadata. These are elapsed times, not an actual AWS billed-duration measurement.

The last two scheduled tests also ran the dashboard and multi-source analysis successfully. All five executions, including the intentional failure, are recorded in [run_history.json](../results/run_history.json) and [execution_history.csv](../results/execution_history.csv). This demonstrates repeatability of the tested pipeline, rather than long-term service uptime.

### Later validation (29 December 2026)

Additional successful one-time scheduler tests verified the post-cleanup pipeline, dynamic course registration and hash-bound human approval. See [the separate 29 December validation](09_dynamic_curriculum.md). These do not demonstrate consecutive daily runs.

### Failure handling

I intentionally raised a ValueError at the beginning of a test execution to check how failures are handled. The workflow returned FAILED and wrote `failure.json` with the error type. I confirmed that the earlier successful run was still available because each execution has its own S3 folder and the handler avoids overwriting existing objects.

Primary validation or SQL reconciliation errors cause the workflow to fail. If EuroJobs is temporarily unavailable, its incomplete status is recorded and the valid primary analysis can continue. A secondary SQL mismatch is recorded as `analysis_failed`. The current Step Functions task does not have its own Retry or Catch configuration, and there is no dead-letter queue. The scheduler retry setting applies to delivering the event, not to rerunning a failed Lambda. A repeated delivery could therefore create another batch.

## Monitoring

I configured two CloudWatch alarms, `skillgraph-pilot-v4-ExecutionsFailed` and `skillgraph-pilot-v4-ExecutionsTimedOut`. They monitor AWS/States metrics, using a sum over a 300-second period, threshold of at least one, one evaluation period and missing data treated as not breaching. The alarms initially showed INSUFFICIENT_DATA. Their configuration is documented, but I did not test a notification or alarm transition, and no SNS notification action was configured.

To review later executions:
1. AWS EventBridge Scheduler > Schedules > daily: verify enabled, timezone, target.
2. Step Functions > state machines > skillgraph-pilot-v4 > Executions: check success/failure, input and timestamps of the scheduled run.
3. S3 > run folder: inspect success/failure and dashboard. Confirm source status and latest report time.
4. CloudWatch > Alarms: inspect failed/timed-out states; investigate a failed query/source and fix the cause. Check Lambda logs if enabled by role.
5. CloudShell > `python src/pilot.py multisource`, `dashboard`, `evidence` from repository root; download saved local files for audit.

Every successful run generates a new dashboard in private S3 storage. Running `pilot.py dashboard` downloads the latest successful dashboard. To see the latest update locally, it needs to be downloaded and opened again. The current command searches the stored run records; a larger system could maintain a pointer to the most recent successful result.

## Keeping the schedule within lab limits

The scheduler depends on the learner lab remaining available and having enough budget. When regular executions are no longer needed, the schedule can be disabled from the EventBridge console. The separate `python src/pilot.py stop-daily` command deletes the schedule rather than simply disabling it. The code and execution evidence should be preserved before changing the schedule. There is no guarantee of future AWS runs after the lab expires or is suspended.

## January 1, 2027 regression validation

The optional TXT inbox screening module was removed and the existing Lambda function upgraded without recreating the workflow or deleting prior S3 results. A manual run began at 19:26:03 UTC on 1 January and produced a success manifest and HTML dashboard. The following values are transcribed from the CloudShell output supplied during validation, not from an independent AWS query.

| Metric | January 1 run |
|---|---:|
| Arbeitnow candidates | 58 |
| Candidates with detected skills | 56 |
| Primary job-skill links | 329 |
| Private course documents | 9 |
| Approved additions | 1 |
| Successfully retrieved public PDFs | 0 |
| Overall course-source status | Partial |
| EuroJobs status | Complete |
| EuroJobs candidates | 300 |
| Explicit early-career EuroJobs candidates | 26 |

The primary advertisement-reach recommendation was Lakehouse Engineering plus ML Development Tools (9 hours, 33 distinct ads, 55 skill links; 11 more ads than the best single workshop). Fresh API samples differ between runs, so these numbers are not a controlled comparison with December and do not replace the original analytical snapshot. This manual run does not demonstrate consecutive daily scheduling.

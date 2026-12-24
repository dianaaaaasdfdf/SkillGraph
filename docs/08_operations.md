# 8. Automation, execution evidence and operations

## Actual scheduler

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
| Original v1 schedule | DISABLED (prevents duplicate old pipeline runs) |

EventBridge schedules the Step Functions execution. The target payload has trigger name, scheduled timestamp and scheduler execution ID. When the daily schedule fires, no user needs to open CloudShell, upload a job file, run a SQL query or generate the HTML. The daily recurrence was configured; the project schedule tests were one-time triggers. Learner Lab access and expiry constrain longer observation. Do not claim daily production history over multiple calendar days.

## Recorded executions

The following actual run history comes from exported S3 manifests and Step Functions execution timestamps, on 24 December 2026. All times UTC (add one hour for Europe/Berlin in December).

| Run | Scheduled time | Lambda started | Finished | Outcome | Evidence |
|---|---|---|---|---|---|
| 1 Manual | - | 16:17:32 | 16:18:08 | SUCCEEDED | 51 candidates, 304 links |
| 2 Controlled failure | - | 16:21:31 | 16:21:31 | FAILED | Injected ValueError; prior run intact |
| 3 Scheduler test | 16:24:12 | 16:24:25 | 16:24:56 | SUCCEEDED | 50 candidates, 300 links |
| 4 Scheduler + analytics upgrade | 16:37:12 | 16:37:51 | 16:38:23 | SUCCEEDED | 50 candidates, 300 links, dashboard |
| 5 Scheduler + multi-source upgrade | 16:59:44 | 16:59:47 | 17:00:47 | SUCCEEDED | 54 primary ads, 300 secondary ads, final dashboard |

Run #5 Step Functions start 16:59:46.086 UTC; end 17:00:47.860 UTC; elapsed **61.774s**. Lambda observed handler runtime from start/finish metadata **60.530s**. These are elapsed timestamps, not the AWS billing duration metric. Three actual successful scheduler deliveries; all five workflow executions are present in [run_history.json](../results/run_history.json) and [execution_history.csv](../results/execution_history.csv). This is proof of repeated functioning including failure and two deployed upgrades, not proof of continuous production uptime.

### Failure handling

The controlled error was deliberately raised at the start of the handler. `failure.json` recorded the exception type, then the state machine was marked FAILED. The previous success manifests remained accessible. Conditional S3 writes and per-invocation path isolate outputs. For a live source error, the primary fails if validation fails; EuroJobs unavailable/partial is recorded and primary analysis can continue. Primary SQL mismatch fails; secondary mismatch marks analysis_failed. There is no state-machine Task retry or DLQ configured. Scheduler's target-delivery retry is different from retrying a failed Lambda execution. Duplicate target delivery could create a second batch, rather than true exactly-once processing.

## Monitoring

Created CloudWatch alarms `skillgraph-pilot-v4-ExecutionsFailed` and `skillgraph-pilot-v4-ExecutionsTimedOut`. Both metrics come from AWS/States, Sum, 300-second period, threshold ≥1, one evaluation period, missing data not breaching. Observed initial state was INSUFFICIENT_DATA. This proves configuration, not a notification delivery or alarm transition test. No SNS action was configured.

Operational procedure:
1. AWS EventBridge Scheduler > Schedules > daily: verify enabled, timezone, target.
2. Step Functions > state machines > skillgraph-pilot-v4 > Executions: inspect new success/failure, input and timestamps. Do not click Start execution when demonstrating automatic scheduling; distinguish manual from scheduled.
3. S3 > run folder: inspect success/failure and dashboard. Confirm source status and latest report time.
4. CloudWatch > Alarms: inspect failed/timed-out states; investigate a failed query/source and fix the cause. Check Lambda logs if enabled by role.
5. CloudShell > `python src/pilot.py multisource`, `dashboard`, `evidence` from repository root; download saved local files for audit.

The dashboard is generated per successful run and stored privately in S3, not automatically published to a public website. `pilot.py dashboard` downloads the most recent success that produced a dashboard; user must open/download again for a refreshed local view. Its selection scans manifests; a production system could maintain an atomically updated latest-success pointer.

## Cost/budget and lab preservation

Check learner lab budget and access before leaving a schedule active. To prevent future scheduled runs when no longer needed, disable from EventBridge in the console, or use `python src/pilot.py stop-daily` which **deletes** the daily schedule. Deletion differs from disabling; choose deliberately. Preserve evidence and code first. The scheduled job cannot be guaranteed to run after lab expiry/suspension.

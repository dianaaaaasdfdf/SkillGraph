# Scheduler and monitoring evidence

On 24 December 2026, I checked the daily schedule in AWS CloudShell after running `python3 pilot.py daily`. The AWS CLI returned the following configuration:

```text
GetSchedule
Frequency            Name                      State       Timezone
cron(0 9 * * ? *)    skillgraph-pilot-v4-daily   ENABLED     Europe/Berlin
```

This confirms that the daily schedule was enabled for 09:00 Europe/Berlin.

After configuring CloudWatch, I checked the two alarms. Their initial status was:

```text
Alarm                         Metric             Status
skillgraph-pilot-v4-ExecutionsFailed    ExecutionsFailed    INSUFFICIENT_DATA
skillgraph-pilot-v4-ExecutionsTimedOut  ExecutionsTimedOut  INSUFFICIENT_DATA
```

These tables are transcriptions of the AWS console output from the lab session. The execution timestamps and observed outcomes are available in [run_history.json](run_history.json). The initial alarm status confirms configuration, rather than a tested notification. See [automation and monitoring](../docs/08_operations.md).

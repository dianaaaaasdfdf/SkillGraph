# Schedule configuration evidence

The project author copied this AWS CLI result into the project conversation on 24 December 2026 after running `python3 pilot.py daily`:

```text
GetSchedule
Frequency            Name                      State       Timezone
cron(0 9 * * ? *)    skillgraph-pilot-v4-daily   ENABLED     Europe/Berlin
```

The two CloudWatch alarms were configured and the console initially returned:

```text
Alarm                         Metric             Status
skillgraph-pilot-v4-ExecutionsFailed    ExecutionsFailed    INSUFFICIENT_DATA
skillgraph-pilot-v4-ExecutionsTimedOut  ExecutionsTimedOut  INSUFFICIENT_DATA
```

These are transcriptions of actual console output, not newly issued API calls from the documentation environment. They supplement the original S3/Step Functions export. The final multi-source run's Step Functions and run metadata are provided in run_history.json.

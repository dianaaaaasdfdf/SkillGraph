# Deployed workflow audit

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../03_architecture.md).


**Evidence:** the state-machine JSON exported by the project author from AWS Step Functions, uploaded on 29 November 2026 as `skillgraph-workflow.asl.json`. A GitHub-safe version with the AWS account ID redacted is retained at [`workflows/state_machine_deployed_REDACTED.asl.json`](../../workflows/state_machine_deployed_REDACTED.asl.json).

## What AWS is actually running

The deployed AWS Step Functions state machine is named `skillgraph-workflow`. It uses Amazon States Language in `JSONPath` mode with a sequential, two-Task workflow:

```mermaid
flowchart TD
    A[Execution input: ingestion_event] --> B[IngestJobs: invoke skillgraph-pipeline]
    B --> C[ExtractSkills: invoke skillgraph-skill-extractor]
    C --> D[Execution ends]
```

| ASL property | Deployed value | Meaning |
|---|---|---|
| `StartAt` | `IngestJobs` | Start with the ingestion Lambda |
| `IngestJobs.Resource` | `arn:aws:states:::lambda:invoke` | Optimized Step Functions Lambda integration |
| `IngestJobs.Parameters.Payload.$` | `$.ingestion_event` | The caller supplies a live or replay request |
| `IngestJobs.ResultPath` | `$.ingestion` | Keep ingestion response in state data |
| `IngestJobs.Next` | `ExtractSkills` | Run extraction after the ingestion task completes |
| `ExtractSkills.Parameters.Payload` | `{}` | Extractor reads its predefined latest S3 inputs |
| `ExtractSkills.ResultPath` | `$.extraction` | Keep the extractor response in state data |
| `ExtractSkills.End` | `true` | End execution following extraction |

The exact **live execution input** tested in the project was:

```json
{"ingestion_event":{"mode":"live"}}
```

The **replay execution input** requires a historical raw batch key:

```json
{"ingestion_event":{"mode":"replay","raw_key":"raw/jobs/batch_20261124_193006_415632.json"}}
```

Do not start the workflow with `{}`: `$.ingestion_event` is required and a missing path will fail at input evaluation.

## Error handling and operational boundaries

1. **Lambda exceptions:** Neither Task currently has a `Retry` or `Catch` field. An uncaught Lambda error (including a lock conflict) causes that Task, and normally the execution, to fail; the extractor is not run after a failed Task.
2. **Returned business errors:** The actual deployed workflow has **no explicit `Choice` guard** for returned statuses. An invocation can succeed at the Lambda service level even if function code returns a JSON error status rather than raising an exception. The ingestion Lambda currently raises exceptions for failed API calls and lock conflicts, and returns `statusCode: 200` on normal success. A future change to error-return behavior could invalidate this assumption.
3. **Input consistency:** A replay of an old batch is a dry run for ingestion, but the second Lambda still reads **latest live job data** from `clean/jobs/analytics/jobs.jsonl`. It is not a fully isolated historical end-to-end replay.
4. **Overlap:** An atomic S3 lock protects concurrent **live ingestion writes**, not the entire two-Lambda workflow. A concurrent extraction step could overwrite the `latest` curated objects. The Scheduler remains **disabled**; unattended overlapping workflows have not been validated.
5. **Manual analytics refresh:** The deployed Step Functions workflow **does not run Glue crawlers, Athena queries, or Parquet CTAS statements**. The two final Parquet snapshots were created manually in Athena after validation.
6. **No automatic retry:** This is acceptable for a tested coursework prototype because blind retries could interact with ingestion side effects or a stale lock. Production scheduling would require a documented recovery and retry policy.
7. **Audit status:** The exported ASL has been reviewed; both tasks were green on 29 November and the complete workflow output was supplied. `IngestJobs.Payload` returned HTTP-style `statusCode=200` and body `status=success`; `ExtractSkills.Payload.status=success`. Refer to [23 — Final execution](final_execution.md). Full event-history export is optional.

## Future robustness option (not deployed)

The proposed [`state_machine_guarded_PROPOSAL_NOT_DEPLOYED.asl.json`](../../workflows/state_machine_guarded_PROPOSAL_NOT_DEPLOYED.asl.json) adds business-status checks before declaring completion. Its `Choice` paths assume that the current ingestion Lambda returns an object with `statusCode` and the extractor returns an object with `status`; test the real service-integration result structure before enabling it. This is **future work**, not a claim about the deployed design.

AWS technical background: [Step Functions Lambda integration](https://docs.aws.amazon.com/step-functions/latest/dg/connect-lambda.html), [Input/output processing](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-input-output-filtering.html) and [Error handling](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-error-handling.html).

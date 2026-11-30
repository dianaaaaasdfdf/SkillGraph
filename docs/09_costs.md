# 09 — AWS cost analysis: measured Lambda execution and monthly scenario

## Executive summary

SkillGraph uses serverless resources, so its main recurring workload consists of two Lambda functions orchestrated by a Standard Step Functions state machine. We measured both Lambda executions from **the same successful live workflow on 29 November 2026**. If the workflow were invoked **once per day for 30 days**, using the same durations and assuming US East (N. Virginia), x86 on-demand rates and **no free-tier discounts**, the **Lambda plus Step Functions component** would cost approximately **$0.0090 per month (less than one cent)**. This is *not the full platform cost or an AWS invoice*: S3, Athena, Glue, CloudWatch, data transfer and account-specific entitlements are considered separately below. The EventBridge Scheduler was configured but **disabled** during the evidence freeze. On 29 November 2026, the author additionally measured **143 S3 objects totalling 175,361,034 bytes** using AWS CloudShell. At an illustrative unchanged footprint and S3 Standard rate, adding **about $0.00376/month** of S3 storage brings the Lambda, Step Functions and S3 storage subtotal to **about $0.01278/month** before free-tier discounts. This still excludes other services and S3 requests.

## A. Measured AWS Lambda usage

The billed duration and allocated memory below come from the author's final **CloudWatch REPORT** messages; maximum memory usage is diagnostic and does *not* determine billing for this 1,024 MB configuration.

| Metric | `skillgraph-pipeline` | `skillgraph-skill-extractor` |
|---|---:|---:|
| Execution time (UTC) | 29 Nov 2026, ~14:47:20 | 29 Nov 2026, ~14:47:29 |
| Reported duration | 8,385.68 ms | 2,647.58 ms |
| **Billed duration** | **8,928 ms (8.928 s)** | **3,099 ms (3.099 s)** |
| Allocated memory | 1,024 MB (1 GB) | 1,024 MB (1 GB) |
| Maximum memory used | 453 MB | 324 MB |
| Initialization duration | 542.12 ms | 450.67 ms |

The workflow reported a duration of **12.734 s** and **four state transitions**. Lambda billing uses the two Lambda billed durations above, **not the total Step Functions wall-clock duration**.

**One workflow's compute:**

`(8.928 s × 1 GB) + (3.099 s × 1 GB) = 12.027 GB-seconds`.

## B. Recurring monthly cost scenario

Assumptions: 30 successful executions over a 30-day month; one ingestion Lambda invocation and one extractor Lambda invocation per workflow; no errors, retries, additional invocations or other background jobs; prices before free tier; 1 GB of allocated memory; on-demand x86 Lambda architecture. **One recorded run is a baseline, not a statistically representative duration estimate.**

| Component | Usage calculation | Indicative cost/month, before free tier |
|---|---|---:|
| Lambda compute | `30 × 12.027 = 360.81 GB-s`; × `$0.0000166667/GB-s` | **$0.006014** |
| Lambda requests | `30 × 2 = 60`; × `$0.20 / 1,000,000 requests` | **$0.000012** |
| Step Functions Standard | `30 × 4 = 120` observed transitions; × `$0.000025/transition` | **$0.003000** |
| **Subtotal: Lambda + Step Functions** | **Measured durations + assumed daily frequency** | **$0.009026 ≈ $0.0090** |

The AWS Lambda published Free Tier includes **400,000 GB-seconds and 1 million requests/month**; Step Functions Standard includes **4,000 transitions/month**. If these allowances apply and are not already exhausted, this scenario would incur **$0 for these two services**. We do not assume the user's AWS Academy Learner Lab receives the same billing treatment, and we do not claim the account was charged this amount.

## C. Other components: estimates only, not measured usage

### Amazon S3

S3 stores dated API snapshots, a mutable job master, JSONL data and Parquet snapshots. The project author checked the bucket with the AWS CLI on **29 November 2026**:

```bash
aws s3 ls s3://skillgraph-lsda-2026/ --recursive --summarize | tail -n 2
```

```text
Total Objects: 143
Total Size: 175361034
```

This is **175,361,034 bytes = 167.24 MiB = 0.16332 GiB**. Unlike the delayed S3 Metrics graph, this command enumerated the objects present when the check was performed. It is a *point-in-time object total*, not a record of every byte-hour billed during November, nor a storage-class breakdown.

**Illustrative S3 Standard storage cost**, assuming all of those bytes are charged at the first-tier `us-east-1` rate and the footprint remains constant for a full month:

`175,361,034 bytes / 1,073,741,824 bytes per billing GB × $0.023 per GB-month = $0.00376/month`.

Here, AWS's published S3 storage examples use **1,073,741,824 bytes per GB**; we therefore divide by 2³⁰, rather than using the decimal GB conversion. The estimate excludes S3 PUT, GET, LIST and DELETE request fees, possible versioned copies, data transfer, and storage-class differences. Bucket contents can grow because daily raw job snapshots are retained, so this price must not be extrapolated as an indefinitely fixed cost.

**Combined indicative subtotal** under the same 30-run Lambda/Step Functions model: `$0.009026 + $0.003756 = $0.012782/month` (about **1.28 US cents**, before free-tier discounts). This is *not* the total platform cost.

### Amazon Athena

The exploratory SQL and CTAS snapshot queries were executed manually; **they are not part of the scheduled two-Lambda workflow**. For illustration, `20 queries × a 10 MB minimum scanned per query = 200 MB` at `$5 per TB scanned` would be about **$0.001 before any allowances**. Actual query costs vary greatly with bytes scanned. The JSONL description table is larger than the Parquet summary, so query selection matters. Query-history bytes scanned were not exported, and this amount must not be presented as measured cost.

### AWS Glue crawlers — observed history and billing caveat

Glue crawlers are used **on demand to infer and register schemas in the Data Catalog**. They are **not included in the deployed daily Step Functions workflow**. On **28 November 2026**, the author recorded one completed run of `skillgraph-jobs-crawler` from the AWS Glue crawler-history page:

| Measured Glue field | Observed value |
|---|---|
| Crawler | `skillgraph-jobs-crawler` |
| Start (UTC) | 2026-11-28 21:21:25 |
| End (UTC) | 2026-11-28 21:22:26 |
| Elapsed time | **61 seconds** |
| Displayed DPU hours | **0.037 DPU-hours** |
| Outcome | Completed; 1 table change, 0 partition changes |

**Resource-usage calculation (not an invoice):** At the published illustrative US East rate of **$0.44/DPU-hour**, `0.037 × $0.44 = $0.01628` is the cost corresponding to the **reported DPU usage**. **It must not be mistaken for the billed fee**: AWS Glue FAQ says crawler runtime has a **10-minute minimum billing duration**. The history page does not explicitly identify the billable DPU quantity or charged amount.

**Minimum-billing scenario:** The ratio `0.037 DPU-h ÷ (61/3600 h) ≈ 2.18 DPU` is consistent with a crawler using roughly two DPUs; the estimate is approximate because the displayed DPU hours are rounded and metering may include overhead. **Assuming 2 billable DPUs**, the ten-minute minimum yields `2 × (10/60) × $0.44 ≈ $0.14667` **per run**. The actual charge must be checked in AWS Billing or the account cost and usage report; the AWS Academy Learner Lab may apply a separate credit/budget accounting model.

**Frequency matters:** One on-demand run under this scenario is roughly **$0.147**; five monthly re-crawls would be roughly **$0.733**; 30 daily re-crawls would be roughly **$4.40**. These are *alternatives*, not expenses already incurred. Since the S3 JSONL structure remains stable and Athena views query its location directly, **daily crawler runs are not required in our deployed setup** unless a schema or source-location update needs discovery.

The earlier **$0.01278/month** subtotal covers only Lambda + Step Functions + static S3 storage; it deliberately **excludes crawler runs**. An illustrative month with **one crawler run** would be approximately **$0.15945** for those included components, *excluding* Athena, CloudWatch, S3 request charges, Scheduler and any other crawlers. That is **not** the project's total AWS bill.

**Supporting evidence:** [`results/final_run/glue_jobs_crawler_run_20261128.json`](../results/final_run/glue_jobs_crawler_run_20261128.json). See [AWS Glue pricing](https://aws.amazon.com/glue/pricing/) and [AWS Glue FAQ](https://aws.amazon.com/glue/faqs/).

### EventBridge Scheduler

A daily schedule `skillgraph-daily-pipeline` is configured, but it remained **disabled during final data freeze**. Actual scheduled invocations in this state: **zero**. If enabled, 30 invocations/month would be far below the publicly advertised 14 million free monthly Scheduler invocations, subject to account eligibility and service pricing. The latest successful workflow was started manually.

### CloudWatch

One workflow failure alarm was created with **no SNS notification action**, and logs were used to collect Lambda performance evidence. CloudWatch storage/ingestion, alarms and retention may have their own charges; the monthly volume and applicable free-tier allowances have not been established. Alarm creation is not proof of successful email notification or a failure-state test.

## D. How to report the estimate without overstating it

A concise, defensible statement is:

> For a hypothetical 30 daily runs using measured Lambda durations, Lambda and Step Functions cost around **$0.0090/month** before free-tier allowances. The S3 bucket was measured at **143 objects (167.24 MiB)**; at a constant S3 Standard footprint, storage adds about **$0.0038/month**, yielding **$0.0128/month** for these components combined. **Athena, Glue crawlers, request charges, CloudWatch and other fees are not included**. This is a public-rate scenario, not an AWS Academy invoice.

For a complete financial estimate, obtain **S3 request counts and month-average byte-hours**, **Athena bytes scanned**, **Glue crawler *actual billing charges* and other crawlers’ historical runs**, **CloudWatch ingestion/retention** and the AWS account's applicable billing model. Recalculate if ingestion runs longer, the pipeline is scheduled more frequently or extra services are automated.

## E. Sources and evidence

1. **Deployed CloudWatch Lambda REPORT lines**, provided by the project author, 29 November 2026. Sanitized measurements: [`results/final_run/lambda_billing_measurements_20261129.json`](../results/final_run/lambda_billing_measurements_20261129.json).
2. **Final Step Functions execution evidence** — [`23_final_end_to_end_execution.md`](appendix/final_execution.md); successful 12.734-second workflow, four transitions.
3. [Official AWS Lambda pricing](https://aws.amazon.com/lambda/pricing/) — on-demand GB-seconds, request prices and Free Tier.
4. [Official AWS Step Functions pricing](https://aws.amazon.com/step-functions/pricing/) — Standard state transitions and Free Tier.
5. [Official Amazon S3 pricing](https://aws.amazon.com/s3/pricing/) and [AWS S3 billing FAQ](https://aws.amazon.com/s3/faqs/) — storage rates, storage-duration billing and byte-to-GB conversion. AWS CLI `--recursive --summarize` output captured from the project bucket on 29 November 2026, saved at [`results/final_run/s3_storage_inventory_20261129.json`](../results/final_run/s3_storage_inventory_20261129.json).
6. [Official Amazon Athena pricing](https://aws.amazon.com/athena/pricing/) — per-query bytes scanned.
7. [Official AWS Glue pricing](https://aws.amazon.com/glue/pricing/) and [Glue FAQ](https://aws.amazon.com/glue/faqs/) — DPU-hour pricing and crawler minimum duration.
8. [Official EventBridge pricing](https://aws.amazon.com/eventbridge/pricing/) — Scheduler monthly invocation allowance.
9. [Official Amazon CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/) — alarms, logging and metrics.

*Rates checked on 29 November 2026. All dollar calculations are USD and assumed to apply to `us-east-1`. AWS pricing and eligibility can change.*

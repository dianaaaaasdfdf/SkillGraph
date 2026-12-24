# 9. AWS cost and scalability

## Measured versus estimated

Observed final handler time: 60.530 seconds, memory configured 1,024 MB. State-machine wall duration: 61.774 seconds. Athena SELECT scan: 240,150 bytes per query, 480,300 total bytes across the two source-specific SELECTs. No invoice or actual billed-duration/storage report was extracted for the final release. The calculations below are illustrative recurring costs, not the user's actual AWS charges.

## Monthly scenario (US East, N. Virginia)

Assume 30 daily successful runs, similar duration and sample volume to final run, no extra tests, x86 Lambda on-demand, standard S3 tier. Assume 50 MB retained per run including raw files, references and outputs (not measured), 90-day retention (not configured), 50 PUT and 100 GET requests per run as illustrative assumptions, 0.5 GB log ingestion/archive per month, two standard CloudWatch alarms. Regional pricing can change; verify before deployment. Figures use public list pricing and exclude free-tier credits unless stated.

| Service | Unit / calculation | USD per month |
|---|---|---:|
| Lambda compute | 30 × 1 GB × 60.530s × $0.0000166667/GB-s | $0.0303 |
| Lambda requests | 30 × $0.20/1M | $0.000006 |
| Step Functions Standard | 30 × 1 Task transition × $0.000025 (retry/extra states excluded) | $0.00075 |
| EventBridge Scheduler | 30 × $1/1M if billed, within advertised 14M monthly free invocations | $0.00003 before allowance |
| Athena SQL | 2 queries × 30 runs × min 10 MB × $5/TB | $0.0030 |
| Glue Data Catalog | Small metadata below advertised free allowance; no v4 crawler/ETL job | $0.00 under allowance |
| S3 Standard storage | 50 MB/run × 90 days = 4.5 GB steady state × $0.023/GB-month | $0.1035 |
| S3 requests | 1,500 PUT × $0.005/1,000 + 3,000 GET × $0.0004/1,000 | $0.0087 |
| CloudWatch alarms | 2 × $0.10/month | $0.20 |
| CloudWatch logs | 0.5 GB × $0.50 ingestion + 0.5 GB × $0.03 storage | $0.265 |
| **Illustrative total** | sum rounded to cents | **~$0.61/month** |

This is a steady-state scenario with 90-day retention under a proposed lifecycle policy, before applicable free tiers for Lambda/Step Functions/CloudWatch. AWS Academy Lab has its own budget/constraints, not necessarily comparable to public pricing. S3 storage volume may be different; note the 8.67 MB ESCO reference is copied into every successful run by the deployed code. Versioned document hashes avoid repeated identical document versions, but there is no configured retention or compaction claimed. Listing existing run history on each invocation also grows; API request counts and logs may be higher with more records.

Athena billing rounds data scan up and charges a 10 MB query minimum, so measured 480,300 bytes should not be billed as exactly 480,300 bytes. The two queries scan the same JSONL batch partition. DDL catalog operations are not expected to scan data. Costs exclude optional NAT gateways, paid job APIs, QuickSight, emails/SNS, expanded scraping, cross-region transfer, human review effort and any other account resources. The estimate assumes no NAT, no paid API or persistent compute. Actual billing depends on regional prices, memory architecture, duration rounding, logs, retention and AWS account usage.

## Cost control

- Bound API pages, delays and timeouts; daily rather than continuous refresh.
- Use S3 batch partitions and query only one batch. At higher scale store normalized facts as Parquet with partition pruning and compression.
- Keep shared ESCO object by hash rather than duplicating it per run; preserve reproducibility with reference manifest. Use an approved retention policy and cost alert.
- Split into source-specific tasks if run time approaches timeout; bound concurrent calls and retries.
- Inspect actual S3 bytes and Lambda REPORT/Billed Duration from AWS logs; retrieve Cost Explorer with permission for real billing before production adoption.

## Pricing references

Official AWS pages (consulted 24 December 2026):
- https://aws.amazon.com/lambda/pricing/
- https://aws.amazon.com/step-functions/pricing/
- https://aws.amazon.com/eventbridge/pricing/
- https://aws.amazon.com/athena/pricing/
- https://aws.amazon.com/glue/pricing/
- https://aws.amazon.com/s3/pricing/
- https://aws.amazon.com/cloudwatch/pricing/

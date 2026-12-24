# 9. AWS cost and scalability

## Measurements from the final run

To estimate what SkillGraph might cost if it runs once a day, I used the measurements from the final successful execution. Lambda had 1,024 MB of memory configured and its observed run time was 60.530 seconds. The complete Step Functions execution took 61.774 seconds. The two data queries in Athena scanned 240,150 bytes each (480,300 bytes in total). I did not obtain an AWS invoice or actual billed-duration and storage report for this version, so the monthly calculations below are estimates.

## Estimated monthly costs (US East, N. Virginia)

I estimated the cost of 30 successful daily runs in a month, using a similar duration and data volume to the final run and no additional tests. I assumed on-demand x86 Lambda, S3 Standard storage, 50 MB of retained data per run, a 90-day retention period, 50 PUT and 100 GET requests per run, 0.5 GB of monthly log ingestion and storage and two standard CloudWatch alarms. The stored data size and request counts were not measured, and the 90-day lifecycle policy was not configured. These assumptions allow an illustrative cost calculation using the public AWS price lists. Free tier credits are excluded unless stated.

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

Under these assumptions, the estimated cost is approximately $0.61 per month once 90 days of data are retained. The actual amount could differ, especially because the AWS Academy lab has its own budget and because additional runs, retries and logs consume resources. The current implementation copies the 8.67 MB ESCO reference into each successful run. Identical versions of course documents are stored using their hashes, but I did not configure a retention or compaction policy. As the number of executions grows, the history listing and request counts may also grow.

An important point in the calculation is that Athena charges a minimum of 10 MB per query, so I used the billing minimum rather than the measured 480,300 bytes. Both queries scan the same batch partition; the DDL registers the table and is not expected to scan data. The estimate excludes NAT gateways, paid job APIs, QuickSight, email/SNS, cross-region transfer and human review effort, which are not part of this cost scenario. Actual billing also depends on AWS region, memory architecture, billable duration, storage, logs and other account usage.

## How I would control costs as the project grows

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

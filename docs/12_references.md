# 12 — Sources and supporting evidence

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](11_references.md).


The technical and academic statements in this repository are based on (a) the project author's actual AWS execution reports and exported source code, (b) the supplied Corvinus/ESCO input files, and (c) the official service documentation linked below. The final report should include exact retrieval dates, source-document page references and screenshots where the assignment requires evidence.

## Input datasets

1. **Arbeitnow.** Job Board API. Endpoint used by deployed code: <https://www.arbeitnow.com/api/job-board-api?page=1>. Record the API batch `retrieved_at` in each raw object and avoid presenting this source as all European vacancies.
2. **European Commission.** ESCO — European Skills, Competences, Qualifications and Occupations. <https://esco.ec.europa.eu/en>. Official skills classification download: <https://esco.ec.europa.eu/en/use-esco/download>. The local source manifest records 13,960 CSV rows and 13,939 distinct concept URIs. **Verify the ESCO release version independently from the original download ZIP metadata.**
3. **Corvinus University of Budapest.** Data Science in Business BSc programme reference for the 2024/25 cohort, file `b-data-science-in-business-2024-2520250612.pdf`, and course source files listed in `SkillGraph_syllabus_source_manifest_v2_verified.json`. The local evidence export includes filenames and source pages/sections; reference those rather than attributing content without documentation.

## AWS documentation and pricing

- [AWS Lambda: Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)
- [Amazon S3: User Guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [AWS Glue: User Guide](https://docs.aws.amazon.com/glue/latest/dg/what-is-glue.html)
- [Amazon Athena: User Guide](https://docs.aws.amazon.com/athena/latest/ug/what-is.html)
- [AWS Step Functions: Developer Guide](https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html)
- [Amazon EventBridge Scheduler](https://docs.aws.amazon.com/scheduler/latest/UserGuide/what-is-scheduler.html)
- [Amazon CloudWatch: User Guide](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)
- [AWS Pricing Calculator](https://calculator.aws/)

Pricing links and the calculation assumptions are collected in [09 — AWS costs](09_costs.md). The original AWS Learner Lab cost/budget conditions are not assumed to be identical to a standard paid account.

## Project evidence to export before submission

- Screenshots: latest S3 raw and curated outputs, Glue data catalog, Athena tables, Step Functions completed executions, CloudWatch alarm and disabled schedule state.
- AWS-generated: current Lambda deployment ZIPs, exact Step Functions ASL definition, relevant SQL query files/IDs, a dated extraction report, raw batch run report, and an Athena snapshot prefix/query execution ID.
- Course/source: ESCO original download metadata, the course programme reference, a verified syllabus manifest and available document page references.

The repository should not present a general AWS service reference as proof that a particular AWS resource was deployed; implementation claims should be supported by the author's actual console screenshots, code or run logs.

## AWS statements verified for the final review

- [Step Functions — invoke Lambda](https://docs.aws.amazon.com/step-functions/latest/dg/connect-lambda.html): an unhandled Lambda exception causes a Step Functions Task to fail; inspect application payloads separately from invocation metadata.
- [Athena — CTAS considerations](https://docs.aws.amazon.com/athena/latest/ug/ctas-considerations-limitations.html): an explicitly specified CTAS destination prefix must be empty.
- [EventBridge Scheduler — target execution](https://docs.aws.amazon.com/step-functions/latest/dg/using-eventbridge-scheduler.html): the scheduler target must have an execution role with suitable permission/trust. Creating a schedule is not equivalent to proving that a disabled schedule has delivered executions.


**ESCO dataset reuse:** The European Commission describes ESCO data as reusable without charge subject to its document-reuse policy. See the [ESCO download privacy/reuse statement](https://esco.ec.europa.eu/en/use-esco/download/privacy-statement). The supplied official English CSV and derived JSONL are retained in `data/esco/`, attributed to the European Commission. This does not imply the project is the author of the classification.

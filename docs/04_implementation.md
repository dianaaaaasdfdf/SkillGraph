# 4. Implementation and reproducibility

I started SkillGraph in November 2026 to explore how university course content aligns with labour-market skills. In December, I added scheduled execution, a second job source, automatic course-document checks and more detailed Athena analysis. The repository focuses on the final December implementation.

## Implementation steps

1. Set up a private S3 bucket, Glue database and Lambda processing function. The pipeline retrieves job advertisements from Arbeitnow and EuroJobs.ai, validates records and stores each run separately.
2. Registered the ESCO reference and selected course evidence. I tested public syllabus availability and configured the automatic processing of eight authorised course documents available in S3.
3. Matched job and course skills, created the integrated Athena fact table and checked the SQL results against the Python calculations.
4. Calculated job demand, documented curriculum coverage, skill combinations, role and seniority segments, and workshop options. The pipeline generates an HTML dashboard and JSON report.
5. Tested the workflow manually, used three one-time scheduler triggers, enabled the daily schedule and deliberately triggered a failure to check that successful reports remain intact. Multi-day operation has not been observed.

The `src/` folder contains the pipeline, and the repository includes the exported results and offline validation tests. The checksums in `src/CODE_SHA256.txt` identify the exact [deployed Python source](https://github.com/dianaaaaasdfdf/SkillGraph/tree/29b85ba4198399191521fce297c47d37357d44aa/src) used to produce the recorded AWS evidence. The code was subsequently reformatted for readability without changing its parsed Python structure. All 15 unit tests and the result consistency checks passed after formatting. That statement describes the December 24 snapshot. On 29 December, the dynamic-registration update to `sources.py` was deployed and verified separately. See [dynamic curriculum registration](09_dynamic_curriculum.md) for the updated source, tests and live results.

The 29 December update enables adding new authorized syllabus documents and registering them in S3 without redeploying Lambda for each new subject.

On 1 January 2027, the optional TXT inbox screening module was removed from the deployment and its dedicated unit test was retired. A subsequent manual execution succeeded; registered syllabus processing and approval integration remained active. The December analytical snapshot and historical checksums are unchanged.

## Main Python files

| File | Responsibility |
|---|---|
| `src/pilot.py` | CloudShell deployment/read-only checks; manual/failure/scheduled tests, upgrades, monitoring and exports |
| `src/pipeline.py` | Handler, primary acquisition and validation, S3 immutable writes, SQL, orchestrated analysis |
| `src/engine.py` | Text cleaning, role keywords, 37 skill regexes, ESCO mapping, curated course matching |
| `src/sources.py` | Public syllabus discovery and PDF validation; private file parsing, review, hash approvals |
| `src/source_registry.json`, `public_urls.json` | Course registration and verified public link overrides |
| `src/eurojobs.py` | Three secondary API calls, ID cleaning, provider alias mapping, segmentation, cross-source comparison |
| `src/analytics.py` | Demand, documented-link coverage, co-occurrence, scenario reach, snapshot change |
| `src/segments.py` | Primary role, seniority and geography cues |
| `src/decision.py` | Enumerate and score feasible one/two-workshop portfolios |
| `src/reporting.py` | Generate human-readable HTML from final metrics |
| `src/pypdf/` | Vendored PDF parser and upstream license |

## Running the offline checks

From the repository root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python tests/validate_evidence.py
```

The first command runs the unit tests, and the second checks whether the exported results agree with the recorded input hashes, original dashboard hash, counts, percentages and workshop constraints. Neither command needs AWS access or reprocesses private source data. The dashboard can be viewed by opening `results/dashboard.html` in a browser.

## AWS setup and execution

I deployed and tested the final version in AWS Academy Learner Lab. I used CloudShell as the terminal for uploading code, starting test runs and checking AWS resources. Once the scheduled workflow was configured, CloudShell was no longer required for the automatic execution itself.

The following steps describe how to reproduce the pipeline. If using a different AWS account, the bucket, database, role and region settings must match that account. In an existing lab, check the deployed resources before installing them again.

1. Select AWS Region **US East (N. Virginia), us-east-1**, which is the region I used. Check that the account has access to the required services.
2. Create or select a private S3 bucket with public access blocked. My bucket was named `skillgraph-lsda-2026`. Bucket names are globally unique, so change `BUCKET`, `DB` and the DDL/output locations in `src/pipeline.py`, along with the SQL files, if using a different bucket or database.
3. Create Glue Data Catalog database `skillgraph_db` (or update code). Ensure Athena primary workgroup is available and can write query results to S3.
4. Configure execution permissions. In the learner lab, I used the existing `LabRole` for Lambda, Step Functions and Scheduler. The services need permission to invoke the appropriate functions or workflow, read and write the necessary S3 locations, run Athena queries and access Glue metadata. Deployment also requires permission to pass the role. In a separate environment, I would use distinct roles with the minimum required permissions and adapt their names in `pilot.py`.
5. Upload the pinned references from the repo root, using your own bucket:

```bash
aws s3 cp reference/SkillGraph_course_skill_evidence_v2_verified.jsonl s3://skillgraph-lsda-2026/clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl
aws s3 cp reference/SkillGraph_esco_reference.jsonl s3://skillgraph-lsda-2026/clean/esco/reference/SkillGraph_esco_reference.jsonl
```

6. Optional authorised course documents: store private copies using the names in `src/source_registry.json`, not public GitHub. From the repo root, where `private/registered_documents/` contains your files:

```bash
aws s3 sync private/registered_documents/ s3://skillgraph-lsda-2026/skillgraph_pilot_v4/syllabus-documents/
```

The original course documents are not included in the repository. Updated files must match the registered course identity or original hash. If these documents are not available, the syllabus scan may be partial or unavailable, but the existing selected course evidence can still be used for the main analysis.

7. Check the existing lab from the repo root:

```bash
python src/pilot.py check
```

The command checks available AWS resources, reference objects, the Glue database, Athena workgroup and LabRole. Some optional resource checks may report not found in a fresh account.

8. Create **only if not already deployed**:

```bash
python src/pilot.py install
```

The install command creates the Lambda function (1,024 MB, Python 3.12, 600-second timeout) and Standard state machine. If they already exist, use `python src/pilot.py upgrade` to update the code while keeping the previous results. Both commands package the Python files and PDF parser. The AWS SDK boto3 is available in CloudShell and Lambda.

9. Verify manual run and inspect results:

```bash
python src/pilot.py manual
python src/pilot.py results
```

Wait until a success or failure manifest is produced; inspect Step Functions execution details. The handler emits separate status files and fails if primary data is invalid or mismatched.

10. Test scheduling once the manual run succeeds:

```bash
python src/pilot.py one-test
```

This creates one test scheduled three minutes later in UTC and prints its planned time. The test schedule is deleted after it completes. After the scheduled time, check the new Step Functions execution. This is how I tested the final multi-source version. The optional `two-tests` command creates test triggers in 3 and 16 minutes.

11. Enable the daily schedule only once; it is **already enabled in the final lab**:

```bash
python src/pilot.py daily
aws scheduler get-schedule --name skillgraph-pilot-v4-daily --query '{Name:Name,State:State,Frequency:ScheduleExpression,Timezone:ScheduleExpressionTimezone}' --output table --no-cli-pager
```

The expected output is ENABLED, `cron(0 9 * * ? *)`, Europe/Berlin. If this schedule already exists, check its settings rather than creating another one.

12. Configure monitoring and export current results:

```bash
python src/pilot.py monitor
python src/pilot.py multisource
python src/pilot.py dashboard
python src/pilot.py evidence
```

These commands configure monitoring, display the latest multi-source results, download the generated dashboard and save the execution evidence. I used the exported files to document the actual results. An intentional failure test is available with `python src/pilot.py failure`, which should only be run in a test environment.

## Reproducing the SQL integration

Use [sql/](../sql/README.md). From the private S3 fact prefix, identify an actual batch ID. In Athena select database `skillgraph_db`, run the DDL if missing and substitute the batch ID. Reproduce the anti-join for each kind independently. The job advertisements may change by the time the query is rerun on a new batch. The stored results represent the exact recorded execution and reference hashes, so a new live run is not expected to return identical counts.

## Reviewing newly extracted course skills

When a valid course document is processed, the run stores skill proposals and the SHA-256 hash of the file. A course coordinator could check the full context, confirm which skills are actually taught and provide an approval JSON file in the private S3 `approved/` folder. The JSON must contain the course `code`, current `sha256` hash and a list of confirmed `skills`. This avoids treating a prerequisite, lecturer biography or passing mention as a learning outcome. The software test checks whether approvals match the current document version. In the final live run there were zero new approvals, so I have not yet demonstrated this process with a course coordinator. 

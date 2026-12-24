# 4. Implementation and reproducibility

## A. Project evolution

1. Original November implementation: Arbeitnow, curated course metadata, ESCO, S3, Lambda, Glue/Athena, workflow; historical 115-ad cohort and scenarios saved separately.
2. Isolated v4 pilot: fresh live API input, quality checks, per-run snapshots and SQL/Python reconciliation, initial manual execution.
3. Automated course discovery: public subject links, PDF validation, authorised S3 document fallback, hash-based approval. The first public-only attempt yielded no valid syllabuses. Added private course file ingestion from eight authorised documents.
4. Scheduler and failure isolation tests: one controlled failure and two one-time scheduler triggers, then updated analytics and dashboard. Confirmed old run results persisted.
5. Multi-source release: EuroJobs connector, canonical tag mapping, separate SQL integration, early-career and EU-cohort analysis, cross-source comparison. One-time schedule executed the updated version successfully. Daily recurrence had already been configured and enabled after the earlier scheduled tests; the multi-source upgrade kept the same target. No next-day observation claimed.

The repository contains the exact combined final code from the three December update bundles and the initial pilot, plus new explanatory documents, export CSVs and offline consistency checks. `src/CODE_SHA256.txt` records the Python files. Do not mix November metrics with December's different method and source sample.

## B. Code map

| File | Responsibility |
|---|---|
| `src/pilot.py` | CloudShell deployment/read-only checks; manual/failure/scheduled tests, upgrades, monitoring and exports |
| `src/pipeline.py` | Handler, primary acquisition and validation, S3 immutable writes, SQL, orchestrated analysis |
| `src/engine.py` | Text cleaning, role keywords, 37 skill regexes, ESCO mapping, curated course matching |
| `src/sources.py` | Public syllabus discovery and PDF validation; private file parsing, review, hash approvals |
| `src/source_registry.json`, `public_urls.json` | Course registration and verified public link overrides |
| `src/syllabus.py` | Optional private TXT inbox for reviewer proposals |
| `src/eurojobs.py` | Three secondary API calls, ID cleaning, provider alias mapping, segmentation, cross-source comparison |
| `src/analytics.py` | Demand, documented-link coverage, co-occurrence, scenario reach, snapshot change |
| `src/segments.py` | Primary role, seniority and geography cues |
| `src/decision.py` | Enumerate and score feasible one/two-workshop portfolios |
| `src/reporting.py` | Generate human-readable HTML from final metrics |
| `src/pypdf/` | Vendored PDF parser and upstream license |

## C. Review the project offline before deploying

From the repository root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python tests/validate_evidence.py
```

Open `results/dashboard.html` in your browser. The evidence test checks input hashes, original HTML hash, counts, percentages and scenario constraints. It does not call any AWS service or reprocess private raw data.

## D. AWS setup (existing learner lab)

The final version is already deployed in the project author's lab. For an existing lab, first check instead of reinstalling. The zip packages are not additional AWS resources. CloudShell is just the authenticated terminal used to execute Python deployment commands and AWS CLI; Lambda runs the actual scheduled pipeline without CloudShell.

For a separate environment, follow the prerequisites explicitly; do not blindly point to another account's bucket.

1. Select AWS Region **US East (N. Virginia), us-east-1**. Confirm authorised account and supported services.
2. Create or select a private S3 bucket. Bucket names are globally unique. Existing code uses `skillgraph-lsda-2026`; change `BUCKET`, `DB`, hardcoded DDL location and output bucket in `src/pipeline.py`, and the SQL files, to your own resources. Ensure S3 public access is blocked.
3. Create Glue Data Catalog database `skillgraph_db` (or update code). Ensure Athena primary workgroup is available and can write query results to S3.
4. Configure execution permissions. The educational deployment uses the existing `LabRole` for Lambda, Step Functions and Scheduler. Do not create broad access policies; ensure permitted trust relationships and access for functions, state machine start/invoke, prefix-specific S3 read/write/list, Athena queries and Glue table metadata. The user installing also needs relevant IAM pass-role/deploy rights. In a separate environment prefer distinct roles; consult institutional administrator. Adapt `pilot.py` role/resource names accordingly.
5. Upload the pinned references from the repo root, using your own bucket:

```bash
aws s3 cp reference/SkillGraph_course_skill_evidence_v2_verified.jsonl s3://skillgraph-lsda-2026/clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl
aws s3 cp reference/SkillGraph_esco_reference.jsonl s3://skillgraph-lsda-2026/clean/esco/reference/SkillGraph_esco_reference.jsonl
```

6. Optional authorised course documents: store private copies using the names in `src/source_registry.json`, not public GitHub. From the repo root, where `private/registered_documents/` contains your files:

```bash
aws s3 sync private/registered_documents/ s3://skillgraph-lsda-2026/skillgraph_pilot_v4/syllabus-documents/
```

The pinned documents are not distributed. Updated files must match the registered course identity or original hash. Without them public acquisition may be partial/unavailable, but baseline curated reference analysis can still operate.

7. Check the existing lab from the repo root:

```bash
python src/pilot.py check
```

The command checks earlier workflow, original schedule, reference objects, Glue database, Athena workgroup and LabRole. For a fresh account the old workflow/schedule do not exist; this is expected.

8. Create **only if not already deployed**:

```bash
python src/pilot.py install
```

It creates Lambda (1024 MB, Python 3.12, 600s) and Standard state machine. Existing v4 resources are updated with `python src/pilot.py upgrade` instead. Do not run install and upgrade unnecessarily or erase historical data. Both commands package the source files and vendored PDF parser; SDK boto3 is available in CloudShell/Lambda.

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

This creates a single test scheduled three minutes ahead, UTC; the instruction will print the planned time. It automatically deletes after completion. Wait until after the scheduled time and inspect the execution in the AWS console. The final deployed onetime schedule was observed to succeed. The optional `two-tests` command creates triggers in 3 and 16 minutes. Avoid duplicate tests if already scheduled.

11. Enable the daily schedule only once; it is **already enabled in the final lab**:

```bash
python src/pilot.py daily
aws scheduler get-schedule --name skillgraph-pilot-v4-daily --query '{Name:Name,State:State,Frequency:ScheduleExpression,Timezone:ScheduleExpressionTimezone}' --output table --no-cli-pager
```

Expected output: ENABLED, `cron(0 9 * * ? *)`, Europe/Berlin. Existing schedule throws ResourceAlreadyExists/Conflict; inspect rather than creating duplicate schedules.

12. Configure monitoring and export current results:

```bash
python src/pilot.py monitor
python src/pilot.py multisource
python src/pilot.py dashboard
python src/pilot.py evidence
```

These last commands generate/locate the latest successful HTML and aggregate reports, and save local evidence JSON. They do not generate fake job data. Inspect the new files and retain private originals. An additional controlled failure test is available using `python src/pilot.py failure` but should only be used in a test environment.

## E. SQL reproduction

Use [sql/](../sql/README.md). From the private S3 fact prefix, identify an actual batch ID. In Athena select database `skillgraph_db`, run the DDL if missing and substitute the batch ID. Reproduce the anti-join for each kind independently. Note that the current final references and source API samples may change, so live reruns are not expected to return identical counts. The archived results represent the recorded date and hashes.

## F. Source-review example

For a valid private or public document, the run stores skill proposals and the document SHA-256. A course coordinator may review the full context and submit an approval JSON to the private S3 `approved/` prefix, with actual `code`, actual current `sha256`, and a list named `skills` of confirmed canonical names. Do not approve inferred prerequisites or generic staff biography references. The system matches approvals against current hash and extracted hits. The final run had zero approved additions; the version-bound approval is unit-tested, not demonstrated with a real coordinator approval. 

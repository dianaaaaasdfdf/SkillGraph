# 02 — Data sources, provenance and refresh policy

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](02_sources.md).


## Why three sources are required

SkillGraph compares job-market demand with the skills documented in a university programme. A job advertisement can describe employer expectations, but it cannot tell us which subjects a degree teaches. A syllabus describes planned course content, but it cannot measure current demand. ESCO provides a reference vocabulary that helps standardize certain skills across these two sources. Using all three sources therefore makes the comparison more informative than analyzing any one dataset separately.

The sources do **not** have the same update cycle. Jobs are collected through a live API; ESCO and course evidence are prepared and reviewed as reference datasets. This is an intentional design decision, not a claim that every source updates daily.

## 2.1 Arbeitnow — job advertisements

**Source and collection.** The ingestion Lambda calls the public Arbeitnow job-board API at `https://www.arbeitnow.com/api/job-board-api?page=1`. It follows API pagination links for a maximum of five pages per live invocation. The data is obtained through HTTP requests with Python's standard library (`urllib`), without a separate scraping service.

**Fields and record identity.** The pipeline uses the source `slug` or URL as its record identifier, with an `arbeitnow:` prefix in the persistent master. It processes title, company, location, description, URL and publication timestamp. This identifies records **within Arbeitnow**; two advertisements with different source IDs could still refer to the same underlying vacancy.

**Storage and transformations.** Each live batch is kept under `raw/jobs/`. Records with missing IDs or descriptions are rejected; repeated IDs within a batch are deduplicated. A SHA-256 fingerprint of selected content fields is compared with the existing `clean/jobs/jobs_master.json` master to classify each retrieved record as new, changed or unchanged. The master preserves `first_seen` and `last_seen` information. The flat `clean/jobs/analytics/jobs.jsonl` file makes all stored jobs available for Glue and Athena, including the preliminary candidate flag.

**Final recorded run (29 November 2026).** The live Step Functions execution retrieved **1,464 unique jobs**, classified **150 as new**, **665 as changed**, and **649 as unchanged**, and left **3,026 distinct source IDs** in the master. The title filter identified **115 candidate data-related jobs**. The counts reconcile: 150 + 665 + 649 = 1,464. These candidates are not a random or comprehensive European labour-market sample, and the list can contain UK, Swiss and remote positions.

**Refresh policy.** Live ingestion runs on demand. An EventBridge Scheduler schedule was created for daily execution but remained **disabled** at the final evidence cutoff. We therefore describe daily execution as configured, **not** as an active or tested unattended service.

## 2.2 ESCO — reference skills and concepts

**Source.** The project uses an English ESCO skills CSV downloaded from the European Commission classification. Its raw `skills_en.csv` contains **13,960 records**. Preparing the JSONL reference and deduplicating by `conceptUri` produced **13,939 distinct concept identifiers**, verified in Athena.

**Prepared fields.** `conceptUri`, `preferredLabel`, `altLabels`, `skillType`, `reuseLevel`, `status` and `description` are preserved in `clean/esco/reference/SkillGraph_esco_reference.jsonl`. The preparation script and import manifest are included in the repository.

**Mapping policy.** The extractor assigns an ESCO URI only where its configured reference label resolves to one unique preferred label in the prepared ESCO dataset. Other technologies are retained as **technology tags** rather than assigned inaccurate identifiers. For example, the ESCO term `SPARK` is not an appropriate mapping for Apache Spark; this was corrected during development. An ESCO mapping should not be confused with proof that a job advert specifies a mandatory requirement.

**Version limitation.** The project materials refer to ESCO version 1.2.1, but the CSV alone does not prove the download version. The official download release metadata and retrieval date should be added to the manifest if available. We do not present an unverified version label as audited metadata.

**Refresh policy.** ESCO is a versioned reference dataset; it is not redownloaded on every Lambda run. Updating the ESCO release requires rerunning preparation, reviewing mappings and recataloging if necessary.

## 2.3 Corvinus — programme and course evidence

**Source and scope.** The university side consists of the Corvinus Data Science in Business programme reference (2024/25 entry cohort) and available syllabi, course-requirement documents and lecture introductions. These were manually checked and converted into structured records.

**Evidence available.** The working catalog contains **9 verified course records** and **71 documented topic-evidence records**. Eight courses have usable topic-level evidence, while one course has limited coverage. The extractor's current reviewed dictionary linked **18 eligible source evidence statements**, representing **14 distinct skills across 7 courses**, on the final run.

**Evidence traceability.** Each topic row retains the course ID, course name, source file, source location or page where supplied, topic phrase, and whether it is eligible for coverage. `DIRECT_TOPIC` means the reviewed syllabus phrase matches the selected skill; `RELATED_TOPIC` represents broader or related subject coverage. Neither establishes teaching depth, proficiency or assessment of that skill.

**S3 inputs.** The catalog is `clean/courses/catalog/SkillGraph_courses_v2_verified.jsonl`. Topic evidence is `clean/courses/skill_evidence/SkillGraph_course_skill_evidence_v2_verified.jsonl`.

**Refresh policy.** These files are updated when a revised official syllabus is obtained and verified. We did **not** implement automatic syllabus scraping or automated PDF interpretation. A manual approval stage helps prevent unsupported claims about what the university teaches.

## 2.4 Differences between the datasets

| Source | Unit of analysis | Update method | Main limitation |
|---|---|---|---|
| Arbeitnow | Source job advertisement | Live API Lambda; scheduled trigger disabled | Five-page, title-filtered sample; duplicate vacancies may have separate IDs |
| ESCO | Distinct skill concept URI | Manual versioned import | Not every vendor technology has a suitable one-to-one concept |
| Corvinus | Course and source-backed topic statement | Manually reviewed reference files | Incomplete syllabus coverage; a missing phrase is not proof of missing teaching |

The different units of analysis are resolved through **job–skill** and **course–skill** relationship tables. Counts of job demand use `COUNT(DISTINCT job_id)`, and quality checks confirm uniqueness of `(job_id, skill_name)` pairs. A direct job-to-syllabus join without this intermediate structure would risk multiplying records and overstating demand.

## 2.5 Source rights and reproducibility

The GitHub repository documents the official source locations, preprocessing scripts, schemas and selected evidence, rather than republishing a complete third-party job feed or copyrighted syllabus PDFs without confirming permissions. The public repository should contain no AWS credentials. The [reproducibility guide](10_reproducibility.md) describes the inputs and AWS setup needed to regenerate analytical results. These are dated samples; reproducing the same counts in the future requires preserving the corresponding source snapshots.

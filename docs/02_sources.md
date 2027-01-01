# 2. Data sources and ingestion

## Why I selected these data sources

| Source | Location / format | How often and how much | Role |
|---|---|---|---|
| Arbeitnow | https://www.arbeitnow.com/api/job-board-api?page=1 - paginated JSON | Up to 5 pages, 1 second delay between pages, 15s timeout/request | Multi-role live postings; description-based skill detection |
| EuroJobs.ai | https://eurojobs.ai/api/v1/jobs - JSON | 3 searches: data analyst, data engineer, data scientist; up to 100 per first page; 8 seconds between requests; 20s timeout | Complementary targeted sample with provider skill tags, country, seniority |
| Corvinus course catalogue | https://www.uni-corvinus.hu/subjects/ - public HTML, linked PDFs if available | Check 9 registered course IDs each run, 1s pause; 7s timeout/request, up to 2 candidate syllabus links | Detect whether detailed English course sheets are available |
| Authorised course materials and curated evidence | Private S3 prefix: PDF/DOCX/Markdown, plus 71 JSONL reference entries | Read existing registered material on public-discovery failure, discover additional private S3 registrations each run; reference snapshot every run | Evidence for course skills, subject to approval |
| European Commission ESCO | Official English skills classification, 13,939 unique concept URIs, version previously recorded as 1.2.1; CSV manifest cannot independently establish release | Pinned JSONL read and snapshotted from S3 on every run; dataset not refreshed automatically | Common skill names for matching |

I started with Arbeitnow because its public API provides job descriptions that can be used for skill extraction. However, the relevant job sample was small, especially for students looking for entry-level positions. I added EuroJobs.ai because it provides more targeted data vacancies as well as skill tags, country and seniority information. This allows me to compare the findings across sources and examine student-oriented job groups without generating artificial advertisements. The source links and references are listed [here](11_references.md).

### Final retrieved records (24 December 2026)

From Arbeitnow, I retrieved five pages containing 1,500 records. All records had unique slugs (posting identifiers), and none were rejected. After filtering the job titles, 54 advertisements remained. In earlier runs, the same collection process produced 37 and 74 duplicates, which shows why duplicate removal is an important part of the pipeline.

For EuroJobs.ai, I searched for data analyst, data engineer and data scientist roles. Each search returned 100 records. The API reported 852, 7,663 and 602 available results respectively, but these totals may overlap and should not be added together. The downloaded sample contained 300 unique relevant advertisements and no rejected records. Of these, 274 had skill tags and 263 had at least one tag that could be mapped to the project's skill dictionary. There were 26 explicit early-career advertisements (14 junior and 12 internship positions) and 212 advertisements with EU country codes. The remaining records were from GB (83), CH (2), NO (2) or an unknown country (1).

The two job boards use different identifiers, so I also checked whether their normalised employer, title and location fields matched. The comparison returned zero exact overlaps, but the same vacancy could still appear under different wording. I therefore keep the two analyses separate. The 1,800 retrieved records should not be confused with the 354 relevant advertisements, and neither sample represents the entire labour market.

## How the curriculum data is collected

One of my goals was to reduce manual syllabus collection. With AI assistance, I developed a function that checks the official Corvinus subject pages for the link labelled "Detailed Course Syllabus Sheet ENG". It accepts links on the allowed institutional domains or an explicitly registered URL. It then checks whether the downloaded file is a PDF, contains readable text and matches the course code. It limits the file size and number of pages, records a SHA-256 hash (a fingerprint of the file) and does not try to bypass a login. The file for manually registered public URLs is currently empty.

I also tested whether this approach could be extended beyond my own programme. In CloudShell, I retrieved two public programme curriculum PDFs:
- Data Science in Business: 8 PDF pages, 46 candidate course-code strings.
- International Business Economics: 7 PDF pages, 62 candidate strings, including a programme identifier that requires exclusion; rotated-text warnings indicate parsing is not guaranteed complete.

This test showed that candidate course codes can be identified from programme-level documents. However, automated processing of additional programmes would still require validating the extracted codes and registering their courses. The deployed version checks nine fixed Data Science in Business public course IDs; the 29 December extension also discovers additional private course registrations dynamically in S3. International Business Economics is not included in the reported coverage KPIs.

During testing, several course pages returned HTTP 404, displayed a message that the syllabus was unavailable or redirected to university sign-in. One page also contained a general university policy PDF, which the course-document check correctly rejected. These results explain why the pipeline could not retrieve a valid detailed public syllabus for any of the nine courses. The code checks the pages automatically and can process valid public files when they become available. I have not yet observed a successful public syllabus download for these nine courses.

### Processing available course documents from S3

I uploaded eight course files that were already available to me once to the private S3 prefix `skillgraph_pilot_v4/syllabus-documents/`. The source registry records filename, course ID, document type, and SHA-256. Documents comprise formal syllabuses, course introductions, requirements slides and seminar material. The ninth course (ADIN011NABB, Software Engineering) has no original registered document here.

After this initial upload, the scheduled pipeline reads and parses the available S3 documents automatically. It checks the course identity, stores the document version using its hash and records where a skill is mentioned (page, paragraph or line). In the final run, nine sources were checked, eight private documents were processed, zero valid public PDFs were found and zero new evidence entries were approved. This is why the syllabus source status is partial. The original course documents are kept outside the public repository. See `src/source_registry.json`.

After the 29 December update, a live scheduled test registered a ninth private document and the following execution added one approved course-skill link. Public PDF retrieval remained unsuccessful. See [dynamic curriculum registration](09_dynamic_curriculum.md). The 24 December results above are preserved as the original analytical snapshot.

For the main curriculum coverage KPI, I used the existing reference file with 71 selected course evidence records. Automatic keyword matching adds information for review, rather than automatically changing the reference. A reviewer can approve a skill using a JSON file that contains the course code, document hash and skill names. If a document changes, the old approval no longer applies to the new version.

### Why use another job source, rather than a larger sample from one board?

Before choosing the second source, I tested Jobicy as well. The remote-job query returned 18 data-related listings, and the junior search returned only one result, a linguistic tester, which was outside my target roles. EuroJobs was more suitable because it returned more relevant advertisements and useful seniority information. Even so, 26 early-career observations are still a small sample. I would prioritise relevant junior roles, geographical coverage and reliable skill information when adding more sources.

## Update frequency and current limitations

The job APIs and public course-page checks are scheduled daily. The ESCO reference and the selected course evidence are reused each day, unless their input files are updated. The pipeline does not log in to Moodle. To automatically collect private course materials in the future, the university would need to provide an authorised API or another way for course owners to supply updated documents.

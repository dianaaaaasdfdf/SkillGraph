# 2. Data sources and ingestion

## Source inventory

| Source | Location / format | Daily acquisition | Role |
|---|---|---|---|
| Arbeitnow | https://www.arbeitnow.com/api/job-board-api?page=1 - paginated JSON | Up to 5 pages, 1 second delay between pages, 15s timeout/request | Multi-role live postings; description-based skill detection |
| EuroJobs.ai | https://eurojobs.ai/api/v1/jobs - JSON | 3 searches: data analyst, data engineer, data scientist; up to 100 per first page; 8 seconds between requests; 20s timeout | Complementary targeted sample with provider skill tags, country, seniority |
| Corvinus course catalogue | https://www.uni-corvinus.hu/subjects/ - public HTML, linked PDFs if available | Check 9 registered course IDs each run, 1s pause; 7s timeout/request, up to 2 candidate syllabus links | Detect whether detailed English course sheets are available |
| Authorised course materials and curated evidence | Private S3 prefix: PDF/DOCX/Markdown, plus 71 JSONL reference entries | Read the registered material when public discovery has not succeeded; reference snapshot every run | Evidence for course skills, subject to approval |
| European Commission ESCO | Official English skills classification, 13,939 unique concept URIs, version previously recorded as 1.2.1; CSV manifest cannot independently establish release | Pinned JSONL read and snapshotted from S3 on every run; dataset not refreshed automatically | Canonical concepts for mapped rules |

Arbeitnow provides a broad, public board sample; EuroJobs adds role-targeted postings and explicit seniority/country metadata. Two acquisition methods make it possible to triangulate rather than assume that a single board represents the market. EuroJobs source adds meaningful sample and segmentation rather than synthetic rows. Provider docs/links and methodological references are [here](11_references.md).

### Final retrieved records (24 December 2026)

Arbeitnow: 5 pages; 1,500 rows; 1,500 unique slugs; 0 duplicate/rejected; 54 title-filtered candidates. Earlier runs had 37 and 74 duplicates; deduplication is necessary even when the last input has no repeats.

EuroJobs.ai: separate searches returned 100, 100, 100 records; provider-reported search pools 852, 7,663 and 602 respectively. These reported pools are not additive because the searches may overlap. The downloaded sample had 300 unique provider IDs, no rejected rows, 300 relevant title-filtered candidates, 274 with non-empty tag arrays, 263 with mapped tags. 26 explicit early-career ads (14 junior + 12 intern), 212 with EU country codes. There are also 83 GB, 2 CH, 2 NO and 1 unknown; the feed is not solely EU.

Arbeitnow and EuroJobs do not share stable IDs. Exact normalized employer/title/location overlap count was 0; this is only a conservative fingerprint, not proof that no vacancy is listed on both boards. Do not combine source denominators or treat 1,800 raw responses as 1,800 relevant jobs. Search queries, page limits, language, posting freshness and provider methods create selection bias.

## Curriculum acquisition and honest automation boundary

The original version relied on manually collected syllabus metadata. The enhanced version attempts automatic discovery on official Corvinus subject pages. Only a link labelled "Detailed Course Syllabus Sheet ENG" on the allowed institutional domains, or an explicitly configured verified URL, is considered. It validates PDF signatures, checks the course code and readable course context, limits size/pages, records SHA-256 and does not automate authentication. The public URL pins file is currently empty.

An exploratory CloudShell test retrieved two programme curriculum PDFs:
- Data Science in Business: 8 PDF pages, 46 candidate course-code strings.
- International Business Economics: 7 PDF pages, 62 candidate strings, including a programme identifier that requires exclusion; rotated-text warnings indicate parsing is not guaranteed complete.

This demonstrated that programme-level course discovery is possible using public documents, but the deployed pilot uses nine fixed Data Science course IDs. Fully automatic multi-programme registry generation is future work. The International Business curriculum has not been used for any skill-coverage KPI.

Public subject checks exposed real source barriers: pages returned HTTP 404, some displayed an unavailable syllabus notice, and others routed the download through university sign-in. A published unrelated university policy PDF was rejected because it was not a course syllabus. These are observed institutional access/publication constraints, not evidence that the underlying courses lack syllabuses. When valid detailed PDFs are made publicly available, the existing connector can check and extract them on subsequent runs; that successful public-document branch has not been observed on these nine courses.

### Authorised fallback

Eight course files, previously available to the project author, were uploaded once to the private S3 prefix `skillgraph_pilot_v4/syllabus-documents/`. The source registry records filename, course ID, document type, and SHA-256. Documents comprise formal syllabuses, course introductions, requirements slides and seminar material. The ninth course (ADIN011NABB, Software Engineering) has no original registered document here.

The scheduler then retrieves and parses available S3 documents automatically, validates identity, records document versions by hash, and finds skill mentions with page/paragraph/line references. Final results: nine sources checked, zero confirmed public PDFs, eight private documents processed, partial status, zero new approved evidence entries. Private text is not committed to GitHub. See `src/source_registry.json`.

A separate existing 71-row curated evidence file is used for the main KPI. The official-public/private extraction is a pipeline contribution but does not silently change the approved evidence. Reviewers can submit a JSON approval tied to current document hash and skill names; only matching current documents are accepted. A changed document must be reviewed again.

### Why use another job source, rather than a larger sample from one board?

A preliminary Jobicy remote-feed trial returned just 18 data-related listings and only one explicit junior search result, which was a linguistic tester, not a target data role. EuroJobs produced much richer targeted data and seniority signals. Coverage is still limited, especially for 26 early-career observations. Any expansion should prioritize legitimate source terms of use, regional coverage, entry-level counts and matching accuracy, rather than sheer volume.

## Source refresh policies

Job API and course availability checks are scheduled daily; the ESCO and curated reference are reused each day. There is no Moodle authentication, scraping or bypass. Production integration would require a university-authorised Moodle API/service account or course owners depositing approved documents through an institutional workflow. The university controls publication and access; no service can guarantee automatic retrieval of files not made available to it.

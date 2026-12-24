# 5. Data quality, cleaning, validation and privacy

## Cleaning and validation

| Stage | How the data is checked or cleaned | Reason |
|---|---|---|
| Primary schema | Record must have non-empty title, description, slug strings, non-empty cleaned description | Avoid invalid joins and unusable postings |
| Primary duplicates | Use source slug, retain first valid occurrence | Prevent double-counting within a run |
| HTML | Remove script/style and tags, unescape entities, collapse whitespace | Consistent regex detection |
| Primary cohort | Case-insensitive title substring against curated data-role keywords | Narrow to relevant jobs; may miss non-English and alternative titles |
| Secondary schema | Non-empty provider ID and title | Stable source-specific key |
| Secondary duplicates | Remove repeated provider IDs across all 3 searches | Avoid overlap within the secondary board |
| Secondary skills | Non-empty tag array; exact normalized aliases; unique tag-to-canonical pair | Distinguish provider labels from primary text mentions |
| ESCO | Map only unambiguous exact preferred-label URI; technology names may remain custom tags | Avoid invented ESCO mappings |
| Course docs | Allowed institutional HTTPS host, selected link, PDF signature, course ID and readable text; private source registry hash/title/ID; limits on sizes and pages | Prevent unrelated/incorrect file use |
| Approval gate | Current SHA-256, course code and canonical skill hit must match approved record | Prevent unreviewed materials changing curated coverage |
| Integration | Match unique ad-skill links to DISTINCT course skills; reconcile SQL results with Python | Avoid multiplicative joins or silent SQL errors |
| Output | Unique request-ID S3 prefix and conditional new-object writes; success only after HTML generation | Preserve prior successes and separate partial failures |

I defined several conditions that prevent the pipeline from producing a misleading result. The primary analysis fails if there are no valid advertisements, the rejection rate exceeds 5%, the reference datasets contain fewer than 71 course evidence rows or 13,939 ESCO concepts, no primary or course skill matches can be found, or Athena and Python return different unmatched pairs.

EuroJobs is handled separately, so a secondary API error is recorded as partial or unavailable. If its SQL comparison fails, the secondary analysis is not reported as verified. The primary processing can still finish, with the secondary source status and errors included in the report.

## Data quality results

| Source/run | Raw | Unique | Duplicates | Invalid | Candidates | With skills | Links |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arbeitnow initial manual | 1,500 | 1,463 | 37 | 0 | 51 | 51 | 304 |
| Arbeitnow first scheduled | 1,500 | 1,426 | 74 | 0 | 50 | 50 | 300 |
| Arbeitnow second scheduled | 1,500 | 1,426 | 74 | 0 | 50 | 50 | 300 |
| Arbeitnow final scheduled | 1,500 | 1,500 | 0 | 0 | 54 | 54 | 323 |
| EuroJobs final scheduled | 300 | 300 | 0 | 0 | 300 | 263 | 1,084 |

The earlier Arbeitnow samples contained 37 and 74 duplicate records. The final sample did not contain any duplicates, but the cleaning step is still necessary because the number of repeated records changes between runs.

On EuroJobs, 274 of 300 advertisements (91.33%) had provider skill tags. The pipeline successfully mapped at least one tag for 263 ads (87.67%). This means 37 ads had no mapped skills: 26 had no provider tags and 11 had tags that could not be matched to the skill dictionary. Unmapped tags such as LLM (47 occurrences), Java (15) and SAP (14) are recorded separately. I can use this list when deciding which new rules to add.

The course scan checked nine courses, processed eight readable private documents, found no verified public PDFs and added no new approved evidence. Its status was partial. The keyword analysis found 15 skill names and matched 206 primary job-skill pairs, covering 53 of the 54 advertisements. I kept these results separate from the main curriculum coverage KPI because a keyword may occur in a lecturer's biography or an introductory example, rather than a learning outcome. For example, mentioning Databricks or Azure does not prove that the course teaches those tools.

## How I tested the pipeline

- 15 offline unit tests passed in the assembled release: deduplication, false gain/overlap/budget constraints, course matching, failure isolation, inbox, URL selection, invalid PDF rejection, approval versioning, metrics, segment cues, dashboard, EuroJobs aliases and partial failure handling.
- Final two Athena SELECTs reconciled to Python on actual records, each scanning 240,150 bytes.
- Five Step Functions executions: four successes and one injected failure. Three successful scheduled triggers, independently recorded in workflow and run manifests.
- The controlled failure intentionally raised ValueError before ingestion. It shows an error manifest and earlier successful records preserved; it does not prove all downstream failure scenarios.
- Additional offline consistency checks on exported aggregate results passed. They verify arithmetic, counts, scenario constraints and source/output hashes; without access to the private raw responses they do not prove that every extracted skill is accurate.

I did not measure precision and recall using an independently labelled test dataset for the final two-source release. A detection rate of 100% for Arbeitnow means every selected advertisement had at least one match, not that every match was necessarily correct. The November manual review is retained as historical evidence and is not used to claim extraction accuracy for the December sample.

## Data privacy

I kept the original job descriptions, private course documents and extracted text snippets in private S3 storage. The final GitHub package contains aggregate results, short skill evidence metadata and information about the sources. AWS credentials, lab tokens and account-specific execution identifiers are not included. Access to private Moodle files requires university permission. For a production system, I would also configure minimum-access roles, encryption and retention policies, audit access and define who can approve course evidence. These are proposed improvements.

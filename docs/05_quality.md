# 5. Data quality, cleaning, validation and privacy

## Cleaning logic

| Stage | Rule and implementation | Why |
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

Invalid-source threshold: primary run fails for empty valid jobs or rejected proportion >5%. Reference shrinkage below 71 course evidence rows or 13,939 ESCO concepts fails. No detected primary matches or no course matches fails. A primary Athena mismatch fails. Secondary API errors produce partial/unavailable status; if its SQL reconciliation fails, secondary analysis is suppressed rather than reported as verified. Separate primary output can still succeed. All secondary errors and statuses appear in the report.

## Quality metrics observed

| Source/run | Raw | Unique | Duplicates | Invalid | Candidates | With skills | Links |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arbeitnow initial manual | 1,500 | 1,463 | 37 | 0 | 51 | 51 | 304 |
| Arbeitnow first scheduled | 1,500 | 1,426 | 74 | 0 | 50 | 50 | 300 |
| Arbeitnow second scheduled | 1,500 | 1,426 | 74 | 0 | 50 | 50 | 300 |
| Arbeitnow final scheduled | 1,500 | 1,500 | 0 | 0 | 54 | 54 | 323 |
| EuroJobs final scheduled | 300 | 300 | 0 | 0 | 300 | 263 | 1,084 |

Secondary provider tags: 274/300 = 91.33% supplied; 263/300 = 87.67% mapped; 37 ads lacked mapped skills (26 with no provider tags + 11 with tags but no mapped canonical label). Unknown tags are retained in a diagnostic count instead of treated as confirmed matches. Example max-frequency unmapped tag: LLM (47 occurrences), Java (15), SAP (14). These frequencies support dictionary maintenance.

Automatic curriculum scan: 9 courses, 8 readable private documents, 0 verified public PDFs, 0 approved additions, partial status. The raw document keyword layer matched 206 of the primary ad-skill pairs, covering 53 of the 54 ads, and detected 15 skill names. This is intentionally a sensitivity layer, not a curriculum-coverage assertion. Databricks/Azure references in a course introduction can describe staff experience, not a learning objective. A true reviewer must check context.

## Tests and verification

- 15 offline unit tests passed in the assembled release: deduplication, false gain/overlap/budget constraints, course matching, failure isolation, inbox, URL selection, invalid PDF rejection, approval versioning, metrics, segment cues, dashboard, EuroJobs aliases and partial failure handling.
- Final two Athena SELECTs reconciled to Python on actual records, each scanning 240,150 bytes.
- Five Step Functions executions: four successes and one injected failure. Three successful scheduled triggers, independently recorded in workflow and run manifests.
- The controlled failure intentionally raised ValueError before ingestion. It shows an error manifest and earlier successful records preserved; it does not prove all downstream failure scenarios.
- Additional offline consistency checks on exported aggregate results passed. They verify arithmetic, counts, scenario constraints and source/output hashes; without access to the private raw responses they do not prove that every extracted skill is accurate.

No measurement of precision/recall against a human-labelled gold standard was conducted for the final multisource release. 100% primary detection means every candidate had at least one match, not that every match is valid. Prior manual review materials from November are not used to make unsupported accuracy claims about December.

## Privacy and governance

Use only authorised copies and permitted public access. Keep raw ad descriptions, private course documents and extracted snippets in private S3; never publish credentials, lab tokens, student information or account-specific identifiers. The published package retains aggregate metrics, short curated skill metadata and source provenance; check provider and university permissions before sharing. Access to Moodle requires institutional approval. Production improvements: least-privilege roles per service, encryption policy, access audit, retention/lifecycle, versioned schema and data-owner review. These are recommendations, not unverified statements about lab settings.

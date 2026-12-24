# 05 — Data quality, validation and evidence controls

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](05_quality.md).


## 5.1 Quality risks and measures

| Layer | Risk | Current control | Remaining limitation |
|---|---|---|---|
| API response | Invalid structure or incomplete records | Check that `data` is a list; reject jobs without ID/description | API changes can still break parsing |
| Ingestion | Duplicates in one batch | Deduplicate on Arbeitnow slug/URL | Same underlying vacancy may have several IDs |
| Incremental data | Silent changes | SHA-256 on selected job fields; new/updated/unchanged counters | Doesn't prove a job remains open |
| Replay | Older saved batch overwrites new data | Replay now read-only for production S3 objects | Replay test is not a full historical reprocessing snapshot |
| Concurrency | Two live invocations overwrite a shared master | Conditional S3 lock; acquisition/release observed in live logs | Parallel-conflict and timeout/recovery scenarios not fully tested |
| Candidate roles | False or missing candidate roles | Transparent title-keyword filter | Role relevance, geography and seniority not fully validated |
| Skill extraction | Ordinary word mistaken for technology | Regex boundaries; Spark/Git corrections; snippets | Some false positives/false negatives remain |
| ESCO mapping | Incorrect skill URI | Only unique preferred-label matches; keep unmatched tags separate | Coverage incomplete; semantic review still needed |
| Syllabus mapping | Wrong conclusion from a missing phrase | Sources/pages and `include_for_coverage` flag; related evidence labels | No complete audit of all course teaching materials |
| Analytics | Latest data mixed with older figures | Parquet snapshot and dated run reports | Dated Parquet snapshots preserve the final 115-candidate cohort; 106 candidates refer to an earlier benchmark |

## 5.2 Recorded checks

- Ingestion repeatability: earlier replay tests showed zero new records in the same saved batch; corrected replay mode now states `persisted_live_outputs=false`.
- Lock test on 28 November: 1,469 downloaded, 0 new, 0 updated and 1,469 unchanged, with S3 lock acquired and released. Final successful 29 November workflow: 1,464 downloaded, 150 new, 665 updated and 649 unchanged, with 3,026 cumulative job IDs and 115 candidates.
- Glue source consistency: 9 courses, 71 documented topic rows and 13,939 ESCO concepts.
- Early curated extraction run: 106 candidate jobs, 103 jobs with ≥1 detected skill, 97.2% detection coverage, 642 links before rule narrowing; course match output: 18 links from seven courses and 14 skills.
- Manual evidence review detected the Spark false positive *“spark new ideas”*. After the corrected deployment, Apache Spark mentions dropped from 32 to 30 and Git from 27 to 23.
- Snapshot test: Athena returned 37 skill comparison rows after CTAS to Parquet.

## 5.3 Important distinction: detection versus accuracy

The fraction of jobs with at least one matched skill is:

`Detection coverage = jobs with ≥1 detected skill / analyzed candidate jobs × 100`.

For the final 29 November cohort, this was `112 / 115 × 100 = 97.4%`. A historical 106-job test produced `103 / 106 = 97.2%`. These percentages show **how often the rules detected at least one listed skill**, not how accurate the individual matches were. Estimating accuracy requires labelled examples and a stated evaluation method.

### Recommended independent manual evaluation (not yet completed)

Take a stratified sample of at least 30 extracted job–skill links, balancing common tools, rare tools and ambiguous words. For each record, inspect the evidence snippet and, when possible, the full description; label it:

- `TRUE_TECHNOLOGY_MENTION` — the named skill/tool is genuinely mentioned.
- `NOT_RELEVANT_MENTION` — ordinary-language use or misleading context.
- `UNCERTAIN` — insufficient context or mixed-language description.

Separately flag whether the mention appears in a **required**, **preferred**, or **general company-description** section. Report precision among reviewed items with counts and examples; do not call this a model-wide precision estimate unless sampling and uncertainty are appropriately handled. For recall, manually annotate job descriptions independently and compare which skills were missed. Keep the manual review CSV and annotation rules in the final repository.

## 5.4 Course-evidence safeguards

The nine verified course catalog records should not be described as nine equally detailed syllabi. Only eight courses currently contribute topic-level evidence, and one source has limited coverage. The course evidence is not a claim about hours taught, grades or student mastery. `DIRECT_TOPIC` indicates a named documented topic, not a verified learning outcome; `RELATED_TOPIC` is weaker evidence and must stay separate.

The zero-coverage category is therefore correctly labelled `NEEDS_CURRICULUM_REVIEW`, not `SKILL_MISSING`. Teaching staff could review current course materials and update the evidence dictionary.

## 5.5 Data freshness

The latest 29 November workflow and frozen 115-candidate snapshots have been reconciled, while historical 106-candidate figures remain separate. The final submission should include a **run manifest** showing:

- UTC ingestion run ID and raw S3 key.
- Number of cumulative master jobs and preliminary candidates.
- Extraction run ID and its candidate count, matched jobs and link counts.
- Source ESCO/curriculum version identifiers.
- Athena query execution ID and Parquet snapshot prefix.

This will prevent results from separate points in time being incorrectly combined.

## Final cohort integrity and interpretation (29 November 2026)

For the 115 preliminary candidates, a separate Athena reconciliation verified **112 valid jobs with detected skills, 0 orphaned job-skill links, and 0 duplicate (`job_id`, `skill_name`) pairs**. The total is **680 job–skill links across 35 observed skill types**. These checks establish relational consistency within the exported analytical layer, not semantic extraction precision.

The candidate sample is a title-filtered set from five API pages, so demand rates must not be presented as representative of all European data jobs. Technology mentions may appear in employer descriptions, optional requirements or contextual prose; even high detection coverage is not a measure of precision. Historical samples and the current 115-job cohort must not be mixed.

## 5.6 Final manual review package (sample exported and preliminarily reviewed)

The reproducible sampling SQL, annotation rules and sample-quality calculations are detailed in [Chapter 25 — Manual Skill Audit Protocol](appendix/manual_validation_method.md). It selects 10 examples from each of three risk groups and separately checks the three final-cohort jobs with no extracted dictionary skills. **A 30-link Athena sample has now been exported and provisionally annotated using the supplied evidence snippets.** An assistant excerpt review found 29 likely valid mentions and one clear false positive: “building deep learning about what is most impactful.” Among 29 likely genuine mentions, only 8 were clearly presented as required skills and 2 as preferred skills in the short excerpts; 18 were general technology/role context and 1 was context-unclear. These are provisional labels, not independent human validation. See [Chapter 26 — Review Findings](appendix/manual_validation_results.md) and the confirmation CSV. The 97.4% figure remains detection coverage, not extraction accuracy.

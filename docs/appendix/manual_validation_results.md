# Manual review findings

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../05_quality.md).


**Cohort:** 29 November 2026 · **Population:** 115 candidate advertisements, 680 distinct job–skill links.  
**Sample:** 30 links from the supplied Athena CSV, ten per predeclared stratum.  
**Review level:** Assistant inspection of the exported `matched_text` and short `evidence_snippet` only. **Not yet independently verified against all 30 complete job descriptions.**

## Summary

Of the 30 sampled job–skill links, **29 appear to name the intended skill or technology** and **one is a clear false positive** in the short text available. These are *provisional excerpt-level decisions*, **not a measured population-wide extraction accuracy, precision or recall**. The sample is stratified equally across three groups and is not a representative sample of all 680 detected links.

| Review group | Links | Likely genuine mentions | Clear false positives |
|---|---:|---:|---:|
| Ambiguous or broad terms | 10 | 9 | 1 |
| Common technologies | 10 | 10 | 0 |
| Other specialized terms | 10 | 10 | 0 |
| **Total** | **30** | **29** | **1** |

### Confirmed issue to investigate: figurative use of “deep learning”

In the sampled **Senior Data Scientist** posting (London), the extractor matched `deep learning` within: **“building deep learning about what is most impactful”**. The text concerns developing *an understanding* of business impact, not the machine-learning technique. Therefore, this record should not be counted as technical deep-learning demand. The frozen snapshot nevertheless retains the match. A future extractor version should add a reviewed safeguard, rerun validation and create a **new dated snapshot**, rather than silently editing historical results.

### Mention of a tool ≠ explicit recruitment requirement

The assistant's provisional contextual labels for the **29 likely valid mentions** were:

| Context visible in excerpt | Count |
|---|---:|
| Explicit candidate requirement or expectation | 8 |
| Preferred / “nice to have” | 2 |
| General context, responsibilities or technology stack | 18 |
| Too little context to classify | 1 |

Examples: `Apache Airflow` appeared under **“Nice to have”** (preferred), whereas `Tableau` was described as a tool **being replaced** (general context). `BigQuery` and `Snowflake` often appeared in the employer's stack or role responsibilities rather than in a clear qualification requirement. `Data Engineering` names a broad professional area and should not be treated as a named software tool.

These labels establish a major limitation of the current KPI: **it measures job advertisements mentioning a technology**, not jobs that make that technology an obligatory hiring criterion. Even if a mention is technically genuine, it may not constitute a required competency.

## Files and confirmation protocol

- [`assistant_prelabelled_30_20261129.csv`](../../results/manual_review/assistant_prelabelled_30_20261129.csv): all 30 source excerpts with assistant-proposed labels, contexts and explanations. This file is a reproducible **review aid**, not independent human evidence.
- [`manual_review_115jobs_for_confirmation.csv`](../../results/manual_review/manual_review_115jobs_for_confirmation.csv): same records, with blank `mention_label`, `mention_context`, `review_note` fields for independent adjudication. Suggested labels are included in separate columns so they can be accepted or corrected.
- [`assistant_preview_summary.json`](../../results/manual_review/assistant_preview_summary.json): machine-readable counts, source checksum, cohort, denominator and verification status.
- [`sql/17_manual_review_stratified_30.sql`](../../sql/17_manual_review_stratified_30.sql): sampling query.
- [`src/quality/summarize_manual_review.py`](../../src/quality/summarize_manual_review.py): accepts **independently completed** labelling fields and computes sample-level diagnostics. Do not run it on the assistant's suggestions as though they were independently confirmed.

To finalize the manual audit, a reviewer should inspect each corresponding full job posting where possible, confirm/correct the proposed labels in the blank fields, and run the summarizer on the completed confirmation CSV. For context-sensitive cases, the full advertisement is especially important. **Never present 29/30 as confirmed extraction precision until this step is complete.**

## Additional tests still useful

Inspect the **three candidate advertisements without detected dictionary skills**, using [`sql/18_jobs_without_detected_skills.sql`](../../sql/18_jobs_without_detected_skills.sql), to identify potential missed technologies. This is a targeted error check, not a formal recall assessment.

## Interpretation for the project

The source-data integrity tests passed (112 linked jobs, zero orphan links, zero duplicated job–skill pairs). The current excerpt sample adds evidence of one semantic false positive and substantial variation in the context of valid skill mentions. Together, these support a **credible, transparent data-quality discussion**, but not a validated claim that every one of the 680 relationships represents a hiring requirement.

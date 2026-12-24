# Manual skill-validation protocol

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../05_quality.md).


## 25.1 Aim and status

The final AWS execution of 29 November 2026 yielded **115 title-filtered candidate advertisements**, **112 jobs with at least one detected dictionary skill**, and **680 unique job–skill links**. Our automated integrity check found zero orphan or duplicate job–skill pairs. Those checks establish that the data can be joined correctly; they do **not** establish that every skill mention is semantically correct or required by an employer.

**Status: SAMPLE EXPORTED; ASSISTANT PREVIEW ANNOTATIONS PREPARED; HUMAN CONFIRMATION PENDING.** No new extraction precision or recall number is claimed here. The previously identified false positive in the phrase *“spark new ideas”* led to a narrower Spark rule. That historical example is evidence of an error found and corrected; it is **not** a newly audited record from the final cohort.

## 25.2 Study design: 30 extracted links, plus unmatched jobs

Use [`sql/17_manual_review_stratified_30.sql`](../../sql/17_manual_review_stratified_30.sql) to obtain an auditable 30-link sample from Athena's `sg_js_latest` and the current 115 candidates. The query selects exactly **ten job–skill links in each of three strata**, provided each stratum contains at least ten eligible links:

| Stratum | Reason for including it |
|---|---|
| `AMBIGUOUS_OR_BROAD` | Higher-risk phrases such as Spark, Git, Snowflake and general methods that may appear outside skill requirements |
| `COMMON_TECHNOLOGIES` | High-frequency technology signals such as SQL, Python, dbt and Azure |
| `OTHER_SPECIALIZED_TECHNOLOGIES` | Less frequent tools and services, ensuring the review is not dominated by common skills |

Within each stratum, records are ordered by a stable MD5 hash of `job_id|skill_name`, rather than by job title or demand rank. This gives a **reproducible systematic pseudo-random ordering**, although the three equal-sized strata are **not proportional to the population of all 680 links**. Treat the findings as a transparent QA sample, not a representative accuracy estimate for all European vacancies. Record the query execution ID and download date with the sample.

Separately run [`sql/18_jobs_without_detected_skills.sql`](../../sql/18_jobs_without_detected_skills.sql), which lists candidate jobs with no recognized skills. The final 29 November cohort had **three** such jobs. Inspect their full descriptions if accessible to check whether any of the 37 dictionary skills was missed. This is a targeted false-negative investigation, **not a complete recall evaluation**.

## 25.3 Manual labelling instructions

The 30-row Athena sample has been exported. Confirm or correct the provisional assistant labels against the full postings where possible, then complete the blank independent review fields in the [annotation template](../../results/manual_review/manual_review_115jobs_template.csv). You may paste the Athena output into that template or add the review columns to the exported CSV. **Do not publish full job descriptions** in a public GitHub repository; preserve a short excerpt and the non-sensitive audit fields, subject to the job board's terms.

For every sampled link, check the `matched_text` and `evidence_snippet`, and open the original posting when the excerpt is insufficient. Assign:

| Column | Allowed values | Interpretation |
|---|---|---|
| `mention_label` | `TRUE_MENTION`, `FALSE_POSITIVE`, `UNCERTAIN` | Does the phrase refer to the *intended* technical concept? |
| `mention_context` | `REQUIRED`, `PREFERRED`, `GENERAL_CONTEXT`, `UNCLEAR`, `NOT_APPLICABLE` | Is it an employer requirement, optional preference, company/project context, or impossible to determine? |
| `review_note` | Short justification | Example: `Spark refers to a motivational phrase, not Apache Spark` |

The two labels answer **different questions**. For example, “We are migrating from Snowflake to Databricks” is a genuine mention of Databricks but may describe the employer's platform rather than an explicit candidate requirement. Likewise, a reference to a candidate's “experience with Git” may be a valid mention and a requirement.

When the excerpt is ambiguous, use `UNCERTAIN`, not `FALSE_POSITIVE`. The review should be consistent across languages and distinguish a tool from an ordinary word wherever context permits.

## 25.4 Indicators and formulas

Calculate the following **after manual labelling**:

**Observed mention validity among determinately labelled sampled links**

`sample mention precision = TRUE_MENTION / (TRUE_MENTION + FALSE_POSITIVE) × 100`

Report the **reviewed sample size**, true count, false count, uncertain count, and separate results for each stratum. If uncertain observations are excluded from the numerator and denominator, disclose that explicitly. Do not generalize the unweighted fraction to all 680 links, because the sample deliberately oversamples specific groups.

**Context breakdown**

Among `TRUE_MENTION` rows, report the numbers tagged `REQUIRED`, `PREFERRED`, `GENERAL_CONTEXT` and `UNCLEAR`. Avoid calling every technology mention an employer requirement. `GENERAL_CONTEXT` is not necessarily a false match.

**Potential missed skills**

For each of the three jobs with no dictionary match, check whether the description contains specific technical skills not recognized by the existing rules. Record concrete examples and recommend rule changes, without claiming formal recall from this small check.

The project-level **97.4% detection coverage** stays separate from these manual metrics:

`112 / 115 = 97.4%` is the share of candidate advertisements where at least one of the 37 rules matched. It is not semantic accuracy, statistical representativeness, precision or recall.

## 25.5 Quality controls and decision rule

If the audit finds a clear new false-positive pattern, describe the rule and the possible effect on ranking/optimization. **Do not silently change the frozen 29 November dataset.** Any rule change requires a new run, data-quality comparison and a **new dated snapshot**. Otherwise, preserve the original 115-job results and present the audit as a limitation or robustness check.

We should not finalize the quality subsection as 'validated extraction accuracy' until a completed annotated sample and its calculations are available. A blank template or unrun SQL is not validation evidence.

## 25.6 Reproduction checklist

1. Confirm `sg_analytics` still reports **115 candidates** and `sg_js_latest` has **680 links**. If the live dataset has changed, label a new cohort rather than comparing different runs.
2. Run `sql/17_manual_review_stratified_30.sql` in Athena; expect up to 30 rows, ten per stratum.
3. Download the results CSV, keep the query execution ID, and label each row using the template.
4. Run `sql/18_jobs_without_detected_skills.sql`; inspect the three no-match job descriptions where available.
5. Run `python src/quality/summarize_manual_review.py <completed_csv>` locally. Its output is a **sample diagnostic**, not a validated global estimate.
6. Update [Data Quality](../05_data_quality.md) with *measured* counts, examples and limitations. Keep source evidence limited to what was actually inspected.

## 25.7 Recorded sample review (29 November 2026)

See [Chapter 26](manual_validation_results.md). The supplied CSV contained 30 distinct job–skill links split equally among the three design strata. The excerpt-only assistant preview identified one clear false positive for figurative “deep learning,” and made 29 provisional true-mention suggestions. It is **not** a completed independent human audit or a population precision measurement. The two CSV files in `results/manual_review/` preserve the audit trail and provide a confirmation template.

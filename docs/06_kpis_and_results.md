# 06 — KPI definitions, measurements and results

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](06_kpis_results.md).


## Measurement population

**Current analytical cohort (29 November 2026):** 115 title-matched candidate advertisements, 112 with at least one detected skill, 680 distinct-record job–skill links reported by Athena, and 35 detected skill names. These include European and remote postings; the data is not a probability sample of European vacancies. Course evidence remains 18 normalized links from 7 courses. The job-ID integrity check **passed** (112 valid jobs with matches; 0 orphaned links; 0 duplicate pairs). The current 35-skill demand ranking is stored in `results/skill_demand_ranking_115jobs_20261129.csv`.

**Historical analytical cohort (106 candidates):** The per-technology demand rates and both workshop optimization tables below were calculated using the earlier **106-job** dataset. They must **not** be presented as calculations over the 115-job dataset. This historical cohort remains useful to illustrate the method until the queries are rerun.

## KPI 1 — Skill demand rate

**Question:** Among the sampled data-job advertisements, how often is a named technology mentioned?

**Definition:**

`DemandRate(skill) = COUNT(DISTINCT job_id mentioning skill) / COUNT(DISTINCT analyzed candidate job_id) × 100`.

**Source:** `sg_js_latest` job–skill links joined with candidate population in `sg_analytics`; output in `sg_final_skill_comparison` and snapshot.

**Current cohort:** `Python = 83 / 115 × 100 = 72.2%`; `SQL = 69 / 115 × 100 = 60.0%`. **Historical cohort:** Python `76/106 = 71.7%`, SQL `64/106 = 60.4%`. Each job counts once for a given skill, even if that word appears repeatedly in the description. Jobs can mention many skills, so percentages across skills should not sum to 100%.

**Interpretation:** This measures mentions in the defined sample, not mandatory requirements or vacancy market share.

## KPI 2 — Documented curriculum coverage

**Question:** In how many reviewed university courses do we find eligible evidence linked to the skill?

**Definition:**

`DocumentedCourses(skill) = COUNT(DISTINCT course_id with eligible matched topic evidence)`.

**Source:** curated `sg_cs_latest`, generated from verified topic records with `include_for_coverage = true`.

**Examples:** SQL has one eligible documented course match; Machine Learning has one; Power BI has two; Python has one related-topic match. An old exact-label query produced two SQL matches before evidence eligibility was applied, which is why the final curated value is one.

**Interpretation:** The metric reports documented evidence coverage, not how deeply a course teaches a skill. Zero means *not matched in available eligible records*.

## KPI 3 — Skills requiring curriculum review

**Question:** Which specific technologies have relatively high observed demand but no eligible matching course phrase?

**Definition:** For specific technologies with `coverage_status = 'NEEDS_CURRICULUM_REVIEW'`, use `DemandRate(skill)` as a **review-priority indicator**. Otherwise the priority is left null. This is not a verified skills-gap measure.

**Current high-priority technologies from the 115-job cohort:**

| Technology | Jobs mentioning it | Demand rate | Current evidence interpretation |
|---|---:|---:|---|
| Databricks | 31 | 27.0% | Needs curriculum review |
| Apache Spark | 30 | 26.1% | Needs curriculum review |
| Azure | 25 | 21.7% | Needs curriculum review |
| Git | 24 | 20.9% | Needs curriculum review |
| dbt | 23 | 20.0% | Needs curriculum review |
| Airflow | 20 | 17.4% | Needs curriculum review |

Broad fields such as `Data Engineering` are excluded from the specific-technology ranking to avoid treating a profession as a single tool.

## KPI 4 — Extraction detection coverage (quality indicator)

`ExtractionCoverage = candidate jobs with ≥1 matched skill / candidate jobs × 100`.

**Latest validated:** 112 / 115 = **97.4%** (29 November 2026; 3 jobs with no detected skill). The current extraction produced **680 job–skill links**, averaging **5.91 detected skill types per candidate advertisement** (including those without matches). It found **35 distinct skill types**, although the extractor implements **37 matching rules**. Earlier benchmarks: 103/106 = 97.2% with the first 37-rule run, versus 101/106 = 95.3% with the original 12-rule SQL prototype. These are detection-coverage measures, **not precision, recall, or proof that each mention is a required skill**.

## KPI 5 — Optimization coverage (decision indicator)

`LinksTargeted(plan) = COUNT(DISTINCT(job_id, skill_name))` for eligible reviewed technologies covered by proposed modules.

`JobsReached(plan) = COUNT(DISTINCT job_id)` with at least one such targeted technology. Both metrics use the **115-candidate cohort** for the refreshed analysis, not the historical sample.

**Current 29 November 2026, illustrative 12-hour scenario:**

| Objective | Selected modules (IDs) | Hours used | Job–skill links targeted | Unique jobs reached |
|---|---|---:|---:|---:|
| **Maximize targeted mentions** | **M1 + M2 + M4** | **12** | **199** | **67** |
| Maximize distinct jobs reached | M1 + M4 + M5 | 12 | 186 | 73 |

The primary objective targets **13 additional links** but reaches **six fewer jobs** than the alternative. At 115 advertisements, those plans respectively reach 58.3% and 63.5% of the sampled candidate jobs with at least one selected technology. These percentages are **not employment rates**.

Both objectives were evaluated for five hypothetical budgets of 8, 10, 12, 14 and 16 hours. The full **10-row observed Athena result** is preserved in `results/optimization_both_objectives_115jobs_20261129.csv`. See [07 — Curriculum Optimization](07_optimization.md) for objective definitions, all scenarios and the 106-job historical comparison.

## Reporting recommendations

Final presentation visuals should show three different denominators clearly:

1. **Cumulative unique source IDs** (3,026 after the verified 29 November live workflow, according to the exported ingestion task payload).
2. **Preliminary job candidates** (115 in the 29 November Athena check; historical analytical cohort: 106).
3. **Jobs with detected skill mentions** (112 of 115 in the latest check; historical initial cohort: 103 of 106).

Mixing these denominators would make percentages misleading. Record the report/snapshot date on every figure. The current Parquet table is a frozen 37-skill snapshot, not a continuously refreshing dashboard.

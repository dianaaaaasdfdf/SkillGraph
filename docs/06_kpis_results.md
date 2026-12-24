# 6. KPI definitions, calculation and actual results

**Reference date:** 24 December 2026, 16:59:47-17:00:47 UTC (17:59:47-18:00:47 Europe/Berlin). Final release `v4-multisource-dashboard`. The [actual report](../results/final_report.json) and [KPI CSV](../results/kpis.csv) are the numeric sources for this section.

## KPIs with explicit measurement logic

Let N be the number of unique title-filtered advertisements in a specific source/cohort, J the set of unique canonical ad-skill pairs, T the project taxonomy's technology subset, and C the set of matched curated course skills. All metrics are calculated independently by source. If a denominator is zero, the code reports null where applicable, not a meaningful 0%.

| KPI | Formula | Arbeitnow | EuroJobs.ai | Use / reference |
|---|---|---:|---:|---|
| Skill detection | 100 × ads with ≥1 canonical link / N | 54/54 = 100.00% | 263/300 = 87.67% | Data quality; source responses + `analytics.stats` |
| Skill demand share (example SQL) | 100 × distinct ads linked to skill / N | 37/54 = 68.52% | 213/300 = 71.00% | Benchmark topics; source-level observable evidence, ESCO canonicalization; `engine`, `eurojobs`, `analytics` |
| Documented technology coverage | 100 × links in J with skill in T and C / links with skill in T | 109/229 = 47.60% | 510/1084 = 47.05% | Curriculum review; curated evidence and ESCO common terminology, SQL joins; `analytics` |
| Technology review share | 100 × technology links lacking documented evidence / all technology links | 120/229 = 52.40% | 574/1084 = 52.95% | Prioritize evidence verification; complement of coverage |
| Workshop opportunity reach | 100 × distinct ads with ≥1 review link addressed by chosen workshops / N | 29/54 = 53.70% | 147/300 = 49.00% | Allocate constrained hours; best jobs-objective plan at 12h cap; `decision` |
| Explicit early-career share | 100 × early-career indicator count / N | 6/54 = 11.11% | 26/300 = 8.67% | Student relevance; primary title cue or provider seniority, not equivalent across feeds |
| Operational test success | successful observed scheduled triggers / observed scheduled triggers | 3/3 overall | same workflow | Repeatability; execution export, not production uptime |

The coverage and workshop KPIs are **project-defined indicators**, not external standards or proof of educational outcomes. Conceptual reference: [ESCO common language](https://esco.ec.europa.eu/en/about-esco/what-esco), providing a consistent skills vocabulary; provider sources establish job evidence. See [references](11_references.md). Computed from actual pipeline facts, not numbers copied from other research.

## 1. Market demand: agreement and differences

| Canonical skill | Arbeitnow (N=54) | EuroJobs (N=300) | Documented in curated evidence? |
|---|---:|---:|---|
| Python | 43 (79.63%) | 226 (75.33%) | Yes, related topic |
| SQL | 37 (68.52%) | 213 (71.00%) | Yes |
| AWS | 10 (18.52%) | 71 (23.67%) | Yes |
| Databricks | 11 (20.37%) | 67 (22.33%) | No documented match |
| dbt | 15 (27.78%) | 63 (21.00%) | No documented match |
| Azure | 6 (11.11%) | 69 (23.00%) | No documented match |
| Apache Spark | 9 (16.67%) | 64 (21.33%) | No documented match |
| Google Cloud | 8 (14.81%) | 52 (17.33%) | No documented match |
| Airflow | 8 (14.81%) | 38 (12.67%) | No documented match |
| Snowflake | 8 (14.81%) | 36 (12.00%) | No documented match |

Python and SQL are prominent in both providers; their presence in the curated documentation supports retaining foundations. dbt and Databricks recur across both sources without documented matches. Azure differs substantially between sources, suggesting the need to examine source coverage/role mix rather than assert precise national demand. Both providers independently yield around 47% documented technology links. Agreement is meaningful as exploratory evidence, but correlated biases and extraction differences prevent a representative market estimate.

The word "documented" does not mean proven teaching depth; Python is explicitly related-topic evidence (Python database handling). Absence does not mean the curriculum never covers a technology. A missing source or a different phrasing can explain a nonmatch.

## 2. Skill combinations

Two technologies often appear together in advertisements. The pipeline computes distinct co-occurring ads and Jaccard overlap: count(A and B) / count(A or B). This is used to bundle topics rather than create workshops independently of their observed combinations.

### Arbeitnow

| Combination | Co-occurring ads | Jaccard overlap |
|---|---:|---:|
| Python + SQL | 30 | 60.00% |
| SQL + dbt | 15 | 40.54% |
| Python + dbt | 13 | 28.89% |
| Power BI + SQL | 11 | 29.73% |
| Databricks + Python | 10 | 22.73% |
| Git + Python | 10 | 23.26% |

### EuroJobs.ai

| Combination | Co-occurring ads | Jaccard overlap |
|---|---:|---:|
| Python + SQL | 182 | 70.82% |
| AWS + Python | 69 | 30.26% |
| AWS + SQL | 68 | 31.48% |
| Azure + Python | 63 | 27.16% |
| Azure + SQL | 62 | 28.18% |
| Databricks + SQL | 61 | 27.85% |

The observed combinations support applied projects that combine SQL/Python foundations with modern data engineering tools. They are associations, not causal relationships.

## 3. Student-oriented cohorts

| Source/cohort | Ads | Detection | Documented technology coverage | Best jobs-objective workshop reach (12h cap) |
|---|---:|---:|---:|---:|
| Arbeitnow - All data roles | 54 | 100.00% | 47.60% | 29 (53.70%) |
| Arbeitnow - Excluding senior titles | 27 | 100.00% | 46.72% | 18 (66.67%) |
| Arbeitnow - Explicit entry-level | 6 | 100.00% | 51.28% | 2 (33.33%) |
| Arbeitnow - EU location cue | 25 | 100.00% | 49.56% | 15 (60.00%) |
| EuroJobs - All | 300 | 87.67% | 47.05% | 147 (49.00%) |
| EuroJobs - explicit early career | 26 | 76.92% | 46.51% | 8 (30.77%) |
| EuroJobs - EU country code | 212 | 90.57% | 45.25% | 112 (52.83%) |

Primary roles: 27 Data Engineering, 11 Data Science, 11 Analytics/BI, 5 Machine Learning. Seniority: 27 senior/leadership, 21 unspecified, 6 explicit entry-level. Geography: 25 EU cues, 10 UK, 7 Swiss, 7 unclassified, 5 unknown/remote. Title and place cues do not verify work authorization or country.

EuroJobs early-career: 26 ads (14 junior, 12 intern); 20 had mapped tags. SQL appears in 18/26 (69.23%), Python in 16/26 (61.54%), Google Cloud in 7/26 (26.92%), Databricks and AWS in 6/26 each. This improves the sample size relative to the primary six explicit entry-level ads, but 26 observations remain small. The 212 EU-coded ads are a different cohort, not necessarily early-career or accessible to a particular student.

## 4. Curriculum sensitivity and snapshot change

The automatic course-document scan produced 15 distinct detected skill names, 206 matched ad-skill pairs and 53 ads with at least one matching mention in readable materials. These are **not verified learning outcomes**, so the main KPI remains the curated baseline. See the report's `automatic_document_mention_analysis` and hypothetical `if_all_document_mentions_confirmed` scenarios for audit.

The latest primary sample has 54 candidates versus 50 in the preceding comparable run. Using the same method, Looker demand increased 10.00% to 12.96% (+2.96 percentage points), Python decreased 82.00% to 79.63% (-2.37 pp). These are short-interval sample changes, not a trend or forecast. A genuine time series requires retained daily runs over weeks/months and controls for sample changes.

## 5. Decision

Prioritize verification of dbt, Databricks, Spark and cloud technologies, rather than assuming curriculum deficiency. Review with coordinators and select a workshop package with the optimization in the next section. Use early-career segmentation as a decision constraint rather than simply optimizing all senior positions.

All detailed ranks, co-occurrences, cohorts and scenarios are exported under `results/`. The denominator for each source and subset is explicitly retained.

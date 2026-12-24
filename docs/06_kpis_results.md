# 6. KPI definitions, calculation and actual results

**Reference date:** 24 December 2026, 16:59:47-17:00:47 UTC (17:59:47-18:00:47 Europe/Berlin). Final release `v4-multisource-dashboard`. The [actual report](../results/final_report.json) and [KPI CSV](../results/kpis.csv) are the numeric sources for this section.

## KPI definitions and calculations

I defined the KPIs around three main questions: which skills are mentioned in relevant vacancies, how often those skills appear in the selected course evidence, and which workshop options could address the largest number of review areas. I also track the reliability of the data collection process.

In the formulas, N is the number of unique relevant advertisements in the selected job source or group. J is the set of unique job-skill pairs, T is the subset of technology skills and C is the set of skills matched to the selected course evidence. The calculations are performed independently for each source. If a denominator is zero, the applicable result is reported as null instead of 0%.

| KPI | Formula | Arbeitnow | EuroJobs.ai | Use / reference |
|---|---|---:|---:|---|
| Skill detection | 100 × ads with ≥1 canonical link / N | 54/54 = 100.00% | 263/300 = 87.67% | Data quality; source responses + `analytics.stats` |
| Skill demand share (example SQL) | 100 × distinct ads linked to skill / N | 37/54 = 68.52% | 213/300 = 71.00% | Benchmark topics; source-level observable evidence, ESCO canonicalization; `engine`, `eurojobs`, `analytics` |
| Documented technology coverage | 100 × links in J with skill in T and C / links with skill in T | 109/229 = 47.60% | 510/1084 = 47.05% | Curriculum review; curated evidence and ESCO common terminology, SQL joins; `analytics` |
| Technology review share | 100 × technology links lacking documented evidence / all technology links | 120/229 = 52.40% | 574/1084 = 52.95% | Prioritize evidence verification; complement of coverage |
| Workshop opportunity reach | 100 × distinct ads with ≥1 review link addressed by chosen workshops / N | 29/54 = 53.70% | 147/300 = 49.00% | Allocate constrained hours; best jobs-objective plan at 12h cap; `decision` |
| Explicit early-career share | 100 × early-career indicator count / N | 6/54 = 11.11% | 26/300 = 8.67% | Student relevance; primary title cue or provider seniority, not equivalent across feeds |
| Operational test success | successful observed scheduled triggers / observed scheduled triggers | 3/3 overall | same workflow | Repeatability; execution export, not production uptime |

I developed the coverage and workshop KPIs for this project. They are calculated from collected data, rather than taken from an established education standard. The [ESCO skills framework](https://esco.ec.europa.eu/en/about-esco/what-esco) provides the consistent skill vocabulary, and the two job-board APIs provide the underlying demand information. The course evidence supplies the other side of the comparison. More details are included in [the references](11_references.md).

## Checking the results in Athena

After the automatic run, I ran SQL queries to verify the fact table, skill demand, curriculum alignment and combinations. The [six queries and actual console results](12_athena_validation.md) provide a second way to inspect the saved snapshot. The additional all-skill coverage check gave 172/323 (53.25%) for Arbeitnow and 510/1,084 (47.05%) for EuroJobs. This should not be confused with the technology-specific KPI in the table above, which uses 109/229 for Arbeitnow.

## 1. Which skills are employers mentioning?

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

Python and SQL are clearly important in both samples. They also appear in the selected course evidence, so I would keep them as foundational skills. More specialised technologies such as dbt and Databricks appear frequently in both sources without a documented course match. Azure is more common in the EuroJobs sample than in Arbeitnow (23.00% versus 11.11%). This difference could be related to the role mix or the way the boards collect and describe vacancies.

Both sources show similar documented technology coverage, around 47%. This provides a useful starting point for curriculum review, but it does not mean that this percentage applies to every data-related vacancy in Europe.

For the coverage calculation, a documented match means that the technology or a related topic appears in the selected course evidence. Python, for instance, is represented through evidence about Python database handling. This does not indicate the level of teaching. A technology without a match may still be covered in another course, an unavailable syllabus or under a different name.

## 2. Skill combinations

Looking only at individual skills can miss useful combinations. I therefore counted the number of distinct job advertisements mentioning each pair of technologies. I also calculated Jaccard similarity, which divides the number of ads containing both skills by the number containing either skill. This helps identify tools that could be taught together in a practical workshop.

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

Python and SQL form the strongest combination in both sources, appearing together in 30 Arbeitnow ads and 182 EuroJobs ads. SQL with dbt and SQL with Databricks also demonstrate how existing foundational skills can be combined with data engineering tools in project-based learning. These results show associations between skill mentions, not causal relationships.

## 3. Are the jobs relevant to students?

| Source/cohort | Ads | Detection | Documented technology coverage | Best jobs-objective workshop reach (12h cap) |
|---|---:|---:|---:|---:|
| Arbeitnow - All data roles | 54 | 100.00% | 47.60% | 29 (53.70%) |
| Arbeitnow - Excluding senior titles | 27 | 100.00% | 46.72% | 18 (66.67%) |
| Arbeitnow - Explicit entry-level | 6 | 100.00% | 51.28% | 2 (33.33%) |
| Arbeitnow - EU location cue | 25 | 100.00% | 49.56% | 15 (60.00%) |
| EuroJobs - All | 300 | 87.67% | 47.05% | 147 (49.00%) |
| EuroJobs - explicit early career | 26 | 76.92% | 46.51% | 8 (30.77%) |
| EuroJobs - EU country code | 212 | 90.57% | 45.25% | 112 (52.83%) |

In the Arbeitnow sample, the 54 ads consisted of 27 Data Engineering, 11 Data Science, 11 Analytics/BI and 5 Machine Learning roles. Half (27) had senior or leadership title indicators, 21 did not specify seniority and only 6 explicitly indicated entry-level work. The location labels contained 25 EU cues, 10 UK, 7 Swiss, 7 unclassified and 5 remote/unknown. These are indicators from the title or location text, rather than verified country or work-authorisation information.

EuroJobs provided 26 explicit early-career ads (14 junior and 12 internship positions), of which 20 had mapped tags. SQL appeared in 18/26 (69.23%), Python in 16/26 (61.54%), Google Cloud in 7/26 (26.92%), and Databricks and AWS in 6/26 each. This is a more useful group for students than the six explicit entry-level ads from Arbeitnow alone, although 26 advertisements is still a small sample. The 212 advertisements with EU country codes are analysed as a separate group; they are not necessarily early-career roles or accessible to every student.

## 4. Additional course evidence and changes between runs

The course document scan identified 15 skill names and 206 matching job-skill pairs, with 53 of the 54 primary ads having at least one matching mention. I kept this comparison as an additional analysis because mentions in readable course materials have not all been verified as learning outcomes. The main coverage calculation still uses the selected course evidence. The extra results are stored in the report under `automatic_document_mention_analysis` and `if_all_document_mentions_confirmed`.

The final Arbeitnow run contained 54 relevant ads, compared with 50 in the preceding comparable execution. With the same calculation method, Looker's share increased from 10.00% to 12.96% (+2.96 percentage points) and Python's share decreased from 82.00% to 79.63% (-2.37 percentage points). These executions were close together in time, so I interpret the differences as changes in the samples rather than a market trend. Daily data over several weeks or months would be needed for meaningful trend analysis.

## 5. Implications for the programme

Based on the results, I would first discuss dbt, Databricks, Spark and cloud technologies with course coordinators to find out which topics are already covered in more detail. I would then use the early-career results when choosing workshops for students rather than relying only on vacancies for experienced professionals. The following section compares possible workshop packages using these findings.

All detailed ranks, co-occurrences, cohorts and scenarios are exported under `results/`. The denominator for each source and subset is explicitly retained.

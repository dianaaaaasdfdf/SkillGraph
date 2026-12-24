# 07 — Curriculum optimization and sensitivity analysis

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](07_decision.md).


## 7.1 Decision problem

SkillGraph's objective is to identify short training topics that would address frequently mentioned technologies in the sampled data-job advertisements. This is an **exploratory planning exercise**, not an official proposal from Corvinus University. The workshop content and teaching hours are assumptions developed for the project. Employer job descriptions are used to estimate *topic relevance*; they cannot establish the actual learning outcomes of a workshop.

The final results on this page use the **115-job analytical cohort reported in Athena on 29 November 2026**. For transparency, the original 106-job optimization is retained below as a historical comparison.

## 7.2 Why technologies are grouped into modules

Job advertisements often mention related technologies together. Pairwise analysis measures the share of jobs mentioning both technologies within jobs mentioning either:

`Jaccard(A,B) = Both(A,B) / (Jobs(A) + Jobs(B) − Both(A,B)) × 100`.

The historical 106-job sample included these examples:

| Technology pair | Jobs mentioning both | Jaccard overlap |
|---|---:|---:|
| Apache Spark + Databricks | 21 | 52.5% |
| Azure + Databricks | 19 | 52.8% |
| Apache Spark + Azure | 17 | 45.9% |
| Git + dbt | 13 | 39.4% |
| Airflow + dbt | 12 | 38.7% |

These **historical** co-occurrence results motivated grouping technologies together. They were not recomputed for 115 jobs, so they are not described as current. Co-occurrence indicates joint mentions, not how difficult or effective a topic would be to teach.

## 7.3 Six proposed workshops and assumptions

| ID | Workshop | Assumed hours | Topics |
|---|---|---:|---|
| M1 | Lakehouse Engineering | 5 | Databricks, Apache Spark, Azure |
| M2 | Analytics Engineering | 4 | dbt, Git, Airflow |
| M3 | Platform Engineering | 3 | Docker, Kubernetes, Terraform |
| M4 | Cloud Data Warehouses | 3 | Snowflake, BigQuery, Google Cloud |
| M5 | ML Development Tools | 4 | PyTorch, Docker, Git |
| M6 | Streaming Technologies | 3 | Kafka, Scala, Apache Spark |

The durations are **not actual course hours**. They represent a simplified budget for introductory workshops. Topics can appear in more than one module. The optimization counts each unique job–skill link only once, preventing double-counting when selected modules overlap.

## 7.4 Exact search and objective definitions

There are `2^6 − 1 = 63` nonempty combinations of six modules. Athena enumerates all 63 with `SEQUENCE(1,63)`, uses a distinct bit flag per module, and calculates cost and coverage for every feasible combination. `SUM(hours)` must not exceed the scenario's budget.

Only detected mentions classified as `SPECIFIC_TECHNOLOGY` and `NEEDS_CURRICULUM_REVIEW` enter the optimization. This is a screening rule: absence of a course match does not establish that a topic is not taught.

Two objectives are compared:

- **MAX_LINKS (primary):** maximize distinct (`job_id`, `skill_name`) requirements mentioned by advertisements and targeted by a selected module.
- **MAX_JOBS (alternative):** maximize distinct job advertisements with at least one targeted technology.

For each objective, the other measure is a tie-breaker, followed by fewer teaching hours and a stable combination ID. This is an **exact solution for the six proposed options**, not a globally optimal university curriculum.

Source query: [`sql/11_refresh_optimization_both_objectives.sql`](../sql/11_refresh_optimization_both_objectives.sql). Complete observed output: [`results/optimization_both_objectives_115jobs_20261129.csv`](../results/optimization_both_objectives_115jobs_20261129.csv).

## 7.5 Primary recommendation at a 12-hour budget (115 jobs)

| Objective | Chosen modules | Hours | Distinct job–skill links targeted | Distinct jobs reached |
|---|---|---:|---:|---:|
| **MAX_LINKS** | **M1 + M2 + M4** | **12** | **199** | **67** |
| MAX_JOBS | M1 + M4 + M5 | 12 | 186 | 73 |

The primary 12-hour package is **Lakehouse Engineering (5 h), Analytics Engineering (4 h) and Cloud Data Warehouses (3 h)**. It targets 199 distinct technology mentions across 67 of the 115 preliminary candidate advertisements (58.3% had ≥1 targeted technology).

The alternative package reaches 73 of the 115 advertisements (63.5%) but targets 186 links. Therefore, choosing the primary objective adds **13 targeted job–skill links**, while choosing maximum job reach reaches **six additional advertisements**. Neither score represents students becoming qualified for these jobs.

## 7.6 Five-budget sensitivity analysis (115 jobs)

| Budget | MAX_LINKS: chosen modules | Hours used | Links | Jobs reached | MAX_JOBS: chosen modules | Hours used | Links | Jobs reached |
|---:|---|---:|---:|---:|---|---:|---:|---:|
| 8 | M1 + M4 | 8 | 132 | 58 | M4 + M5 | 7 | 100 | 60 |
| 10 | M2 + M3 + M4 | 10 | 158 | 63 | M4 + M5 + M6 | 10 | 144 | 70 |
| 12 | M1 + M2 + M4 | 12 | 199 | 67 | M1 + M4 + M5 | 12 | 186 | 73 |
| 14 | M2 + M3 + M4 + M6 | 13 | 202 | 69 | M3 + M4 + M5 + M6 | 13 | 172 | 74 |
| 16 | M1 + M2 + M3 + M4 | 15 | 244 | 72 | M1 + M3 + M4 + M5 | 15 | 214 | 77 |

Budget is a **maximum**, not a requirement to use all hours. For example, the MAX_LINKS optimizer uses 13 hours under a 14-hour budget. Because the objective is links, the number of jobs reached need not be monotonically increasing in the best *link-optimized* plan as budget changes.

Moving from a 12-hour to a 14-hour budget increases the best link coverage only from 199 to 202, while the 16-hour budget increases it to 244. The additional hours are not guaranteed to yield proportionate educational benefits.

## 7.7 Earlier 106-job result and change in recommendation

In the earlier 106-job cohort, the MAX_LINKS winner at 12 hours was **M1 + M2 + M3**, targeting 194 links across 66 jobs. The refreshed 115-job analysis selects **M1 + M2 + M4**, targeting 199 links across 67 jobs. The choice changed from Platform Engineering to Cloud Data Warehouses.

This change demonstrates **sample and model sensitivity**. It does **not** establish a market trend between 28 and 29 November: the job source is a bounded recent API sample, the candidate list changed, and the dictionary contains keyword-based matches.

## 7.8 Interpretation and limitations

The 12-hour MAX_LINKS solution is preferred **for this project**, because the project question concerns employer skill demand rather than maximizing the count of advertisements touched. Before any university decision, these options would need to be tested against actual syllabi, student prerequisites, lecturer capacity, workshop depth and learning effectiveness.

Other limitations include unvalidated job-description requirements, omitted technologies outside the 37-rule dictionary, evolving ESCO/technology mappings and source-market sampling bias. The result should be communicated as a **demand-informed review priority and hypothetical module selection**, not as a proven education or employability outcome.

# 7. Prescriptive analytics: constrained workshop allocation

## Why optimization?

A programme director may only have a limited budget of optional teaching hours. Selecting technologies in rank order could double-count the same ads and overlook combinations. SkillGraph therefore converts unmatched canonical ad-skill pairs into a transparent combinatorial allocation model.

### Candidate portfolio assumptions

These are proposed workshops and estimated instructional hours for scenario analysis, not existing approved courses, not measured cost or student learning outcomes. Maximum two workshops per scenario.

| Workshop | Hours | Canonical topics |
|---|---:|---|
| Lakehouse Engineering | 5 | Databricks, Apache Spark, Azure |
| Analytics Engineering | 4 | dbt, Git, Airflow |
| Platform Engineering | 3 | Docker, Kubernetes, Terraform |
| Cloud Data Warehouses | 3 | Snowflake, BigQuery, Google Cloud |
| ML Development Tools | 4 | PyTorch, Docker, Git |
| Streaming Technologies | 3 | Kafka, Scala, Apache Spark |

For each option form the union of topics, then filter the actual set of unmatched (ad, skill) pairs to topics in the union. Count each pair once, and each ad once, regardless of overlapping workshops. The objective is either maximize distinct ads addressed by at least one review link ("jobs"), or maximize distinct review links addressed ("links"). Both are opportunity signals, not newly eligible jobs or estimated employment outcomes.

The algorithm enumerates 6 singles + 15 unordered pairs = 21 candidate portfolios. For each of 5, 6, 7, 8, 9 and 12 hours, keep feasible choices. Maximize the primary objective, break ties using the other objective, then fewer hours and stable lexical tie-break. With so few combinations enumeration is exact and easily auditable. This is a form of budget-constrained maximum coverage (see [references](11_references.md)). At large numbers of modules, mixed-integer optimization or approximation may be needed. Budget hours and workshop contents can be changed in `src/decision.py`.

## Actual result: 12-hour budget cap

| Cohort | Objective | Best option | Hours | Ads | Links | Best single ads | Net ads vs best single |
|---|---|---|---:|---:|---:|---:|---:|
| Arbeitnow (54) | Jobs | Analytics Engineering + ML Development Tools | 8 | 29 | 47 | 20 | +9 |
| Arbeitnow (54) | Links | Lakehouse Engineering + Analytics Engineering | 9 | 22 | 59 | 20 | +2 |
| EuroJobs.ai (300) | Jobs | Lakehouse Engineering + Analytics Engineering | 9 | 147 | 301 | 112 | +35 |
| EuroJobs.ai (300) | Links | Lakehouse Engineering + Cloud Data Warehouses | 8 | 145 | 316 | 112 | +33 |
| EuroJobs EU-coded (212) | Jobs | Lakehouse Engineering + Cloud Data Warehouses | 8 | 112 | 244 | 85 | +27 |
| EuroJobs early-career (26) | Jobs | Lakehouse Engineering + Cloud Data Warehouses | 8 | 8 | 26 | 7 | +1 |

The objectives differ in how they distribute benefit: ads maximize breadth, links maximize the volume of matched review opportunities. All portfolios use no more than two workshops; the 12-hour cap is not a requirement to spend 12 hours. Best singles are the maximum distinct-ad reach among feasible singles and the comparison is relative to that baseline even for the links objective.

## Budget sensitivity of jobs objective

| Hour cap | Arbeitnow reach | EuroJobs all reach | EuroJobs early career reach | EuroJobs EU reach |
|---|---:|---:|---:|---:|
| 5 | 20 ads, 4h | 112 ads, 5h | 7 ads, 5h | 85 ads, 5h |
| 6 | 23 ads, 6h | 125 ads, 6h | 8 ads, 6h | 97 ads, 6h |
| 7 | 29 ads, 7h | 125 ads, 6h | 8 ads, 6h | 97 ads, 6h |
| 8 | 29 ads, 8h | 145 ads, 8h | 8 ads, 8h | 112 ads, 8h |
| 9 | 29 ads, 8h | 147 ads, 9h | 8 ads, 8h | 112 ads, 8h |
| 12 | 29 ads, 8h | 147 ads, 9h | 8 ads, 8h | 112 ads, 8h |

The table is a decision frontier: more time does not necessarily increase opportunity reach, because the portfolio is capped at two workshops and skill coverage overlaps.

## Recommendations to stakeholders

1. **Programme director / course coordinators:** validate the high-frequency unmatched skills (dbt, Databricks, Azure, Spark, cloud warehouses), particularly where automatic mention analysis suggests possible existing content. Do not allocate a workshop solely because it is not found in current documents.
2. **Career services:** pilot Lakehouse Engineering + Cloud Data Warehouses (8h) when focusing on the EU-coded cohort; this reaches at least one review link in 112/212 ads (52.83%) versus 85 for the best single (27 additional ads). For explicit early-career ads the improvement is only 8 vs 7; a single workshop may be a more economical option while collecting additional evidence.
3. **Programme-wide alternative:** if maximizing breadth across the larger EuroJobs sample, Lakehouse + Analytics reaches 147/300 ads (49%); the Arbeitnow sample instead prefers Analytics + ML tools. The divergence is an argument for segmentation and stakeholder judgement.
4. **Measure after implementation:** faculty confirm learning objectives and pre/post assessment results, career services monitor workshop participation and skills feedback, and IT monitors scheduled pipelines. These additional outcomes are proposed, not already measured.

All scenarios and objective-specific rankings are in [workshop_scenarios.csv](../results/workshop_scenarios.csv). No synthetic job records were used. The workshops are hypothetical planning assumptions.

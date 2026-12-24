# 7. Workshop optimization and recommendations

## Why optimization?

After identifying the skills that require further curriculum review, I wanted to take the analysis one step further and consider how the university could use a limited number of teaching hours. Simply choosing the two most popular skills could target the same advertisements twice. I therefore developed an optimization model that evaluates combinations of workshop topics instead of just individual skill rankings.

### Proposed workshops

I defined six example workshops based on related technologies. The hours are assumed for the purpose of comparing scenarios. They are not officially approved courses or measured teaching durations. Each scenario allows a maximum of two workshops.

| Workshop | Hours | Canonical topics |
|---|---:|---|
| Lakehouse Engineering | 5 | Databricks, Apache Spark, Azure |
| Analytics Engineering | 4 | dbt, Git, Airflow |
| Platform Engineering | 3 | Docker, Kubernetes, Terraform |
| Cloud Data Warehouses | 3 | Snowflake, BigQuery, Google Cloud |
| ML Development Tools | 4 | PyTorch, Docker, Git |
| Streaming Technologies | 3 | Kafka, Scala, Apache Spark |

For each workshop combination, the code combines all its topics and matches them against the job-skill links identified for curriculum review. If two workshops contain the same skill, the matching pair and advertisement are counted only once.

I used two objectives:

- **Jobs:** maximise the number of different advertisements with at least one review skill addressed by the selected workshops.
- **Links:** maximise the number of different job-skill review links addressed by the selected workshops.

The first objective gives a broader view of the advertisements reached, while the second focuses on the volume of skills addressed. Neither measures how many jobs a student becomes qualified for.

The model evaluates six single workshops and 15 different pairs, giving 21 possible combinations. For each of the time limits (5, 6, 7, 8, 9 and 12 hours), it compares only the combinations that fit the limit. It selects the option that maximises the main objective, then uses the second objective, fewer hours and the workshop name to resolve ties.

Since there are only 21 combinations, testing every possibility is practical and gives an exact best solution for the defined scenario. This approach is related to the budgeted maximum coverage problem (see [references](11_references.md)). A much larger list of workshops could require a different optimization method. The definitions and time limits are in `src/decision.py`.

## Actual result: 12-hour budget cap

| Cohort | Objective | Best option | Hours | Ads | Links | Best single ads | Net ads vs best single |
|---|---|---|---:|---:|---:|---:|---:|
| Arbeitnow (54) | Jobs | Analytics Engineering + ML Development Tools | 8 | 29 | 47 | 20 | +9 |
| Arbeitnow (54) | Links | Lakehouse Engineering + Analytics Engineering | 9 | 22 | 59 | 20 | +2 |
| EuroJobs.ai (300) | Jobs | Lakehouse Engineering + Analytics Engineering | 9 | 147 | 301 | 112 | +35 |
| EuroJobs.ai (300) | Links | Lakehouse Engineering + Cloud Data Warehouses | 8 | 145 | 316 | 112 | +33 |
| EuroJobs EU-coded (212) | Jobs | Lakehouse Engineering + Cloud Data Warehouses | 8 | 112 | 244 | 85 | +27 |
| EuroJobs early-career (26) | Jobs | Lakehouse Engineering + Cloud Data Warehouses | 8 | 8 | 26 | 7 | +1 |

The results depend on the objective. For example, in the EuroJobs sample, Lakehouse Engineering plus Analytics Engineering reaches 147 ads, while Lakehouse Engineering plus Cloud Data Warehouses addresses 316 different review links. The 12-hour limit does not require the university to use all 12 hours. The last two columns compare distinct advertisements reached with the best feasible single workshop, even when the main optimization objective is links.

## Checking the workshop ranking in SQL

I also reproduced the jobs-objective ranking in Athena using the same workshop options and hours. The [SQL result](12_athena_validation.md#6-check-the-workshop-recommendations) gave the same best options as Python: 29 of 54 Arbeitnow ads and 147 of 300 EuroJobs ads. I ran this as a manual check against the saved data. It verifies the ranking for the two full source cohorts, not the early-career or EU-specific scenarios.

## How the teaching-hour limit affects the results

| Hour cap | Arbeitnow reach | EuroJobs all reach | EuroJobs early career reach | EuroJobs EU reach |
|---|---:|---:|---:|---:|
| 5 | 20 ads, 4h | 112 ads, 5h | 7 ads, 5h | 85 ads, 5h |
| 6 | 23 ads, 6h | 125 ads, 6h | 8 ads, 6h | 97 ads, 6h |
| 7 | 29 ads, 7h | 125 ads, 6h | 8 ads, 6h | 97 ads, 6h |
| 8 | 29 ads, 8h | 145 ads, 8h | 8 ads, 8h | 112 ads, 8h |
| 9 | 29 ads, 8h | 147 ads, 9h | 8 ads, 8h | 112 ads, 8h |
| 12 | 29 ads, 8h | 147 ads, 9h | 8 ads, 8h | 112 ads, 8h |

The table shows why testing different limits is useful. For example, increasing the EuroJobs time limit from 9 to 12 hours does not reach any additional advertisements. The best feasible combination already fits within nine hours. For the early-career group, the number of ads reached increases from seven to eight at six hours and does not increase further. This suggests that a shorter workshop plan may sometimes be sufficient.

## Recommendations to stakeholders

1. **Programme director and course coordinators:** first review high-frequency unmatched skills such as dbt, Databricks, Azure, Spark and cloud warehouses. Check whether these topics are already covered in the programme before adding new training.
2. **Career services:** for the EU-coded EuroJobs group, I would recommend considering the Lakehouse Engineering and Cloud Data Warehouses combination. The eight-hour option reaches 112/212 ads (52.83%), compared with 85 for the best single workshop. However, the explicit early-career results show only one extra ad reached (8 rather than 7), so a single workshop might be more reasonable until more student-oriented data is available.
3. **Programme-wide training:** if the goal is to reach the largest number of ads in the full EuroJobs sample, Lakehouse Engineering plus Analytics Engineering reaches 147/300 ads (49%). The Arbeitnow sample instead favours Analytics Engineering plus ML Development Tools. This difference is a reason to consider the target job group before choosing a workshop.
4. **Evaluate the proposed training:** if any workshop is implemented, I would suggest collecting feedback and measuring student skills before and after the workshop. Career services could monitor participation and university IT could monitor the scheduled pipeline. These outcomes would need to be measured separately.

All scenarios and objective-specific rankings are in [workshop_scenarios.csv](../results/workshop_scenarios.csv). The job advertisements are real; the six workshop options and hours are hypothetical planning assumptions.

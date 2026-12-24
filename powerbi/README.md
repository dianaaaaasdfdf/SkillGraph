# Power BI report

[SkillGraph_Dashboard.pbix](SkillGraph_Dashboard.pbix)

I built this report in Power BI Desktop using the aggregate results from the 24 December 2026 AWS run. The report adds interactive analysis for programme directors, course coordinators, career services and students.

## Report pages

| Page | Purpose |
|---|---|
| Labour Market Overview | Compare skill demand across Arbeitnow and EuroJobs.ai and show the selected source and cohort KPIs. |
| Curriculum Alignment | Compare documented and unmatched technology links and identify skills for further review. |
| Skill Relationships | Explore joint advertisement counts and Jaccard similarity, supported by the Athena skill-pair results. |
| Workshop Optimization | Select a target group, teaching-hour budget and optimization objective; examine the recommended workshop portfolio and budget sensitivity. |

## Data model

Seven imported CSV tables use the same recorded batch: `kpis`, `skill_demand`, `technology_cooccurrence`, `workshop_scenarios`, `cross_source_demand`, and the two Athena exports for curriculum review priorities and skill co-occurrence. The `DimScope` dimension uses `source | cohort` as a key to filter the four cohort-level tables. The three cross-source/Athena comparison tables remain separate because their results refer to the full samples.

DAX measures calculate the documented coverage and review rates using the technology-link counts. Demand and similarity percentages stored on a 0–100 scale are divided by 100 for percentage display. Single-cohort KPIs use SELECTEDVALUE to avoid adding overlapping cohorts. The workshop measures display the scenario selected by cohort, budget and objective, rather than recalculating the optimization algorithm in Power BI; the AWS pipeline computes the scenarios.

## Findings from the recorded snapshot

- EuroJobs.ai: 300 relevant advertisements; 263 with mapped skills (87.67%); 510 of 1,084 technology skill links matched documented course evidence (47.05%).
- Python and SQL occurred together in 182 EuroJobs.ai advertisements, with 70.82% Jaccard similarity.
- Under a 12-hour budget and the jobs objective for all EuroJobs.ai data roles, Lakehouse Engineering plus Analytics Engineering reaches 147 advertisements (49.00%) in nine teaching hours.
- For the 26 explicit early-career EuroJobs.ai advertisements, the eight-hour portfolio of Lakehouse Engineering plus Cloud Data Warehouses reaches eight advertisements (30.77%). A six-hour portfolio reaches the same number of advertisements, but workshop choices and skill-link coverage differ.

These figures describe the recorded samples and the available course evidence. A review skill is not necessarily absent from the curriculum, and advertisement reach is not a measure of job eligibility.

## Opening and refreshing

Download the PBIX and open it in a compatible version of Power BI Desktop. It contains an imported snapshot, so the existing visuals can be viewed without connecting to AWS. To refresh manually, download the repository and update the local CSV file paths in Power Query to point to the files in [results](../results/README.md), including the Athena exports. The AWS pipeline is scheduled, but the Power BI report does not have a live Athena connection or an automatic Power BI Service refresh configured.

The original AWS-generated [HTML dashboard](../results/dashboard.html) remains available separately.


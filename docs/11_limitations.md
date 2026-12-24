# 11 — Limitations, interpretation and future improvements

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](10_limitations_rubric.md).


SkillGraph demonstrates a functioning three-source integration and an explainable analytical method. At the same time, several limitations affect how the results should be interpreted.

## 1. Job-market representativeness

Live ingestion retrieves up to five pages from a single public job feed. The final 115-job analytical cohort dated 29 November 2026 was selected by title keywords, not randomized sampling or a validated graduate-role classification. Earlier 106-job and 110-candidate datasets are historical and must not be mixed with the final cohort. The population may overrepresent particular sectors, geographies or types of employer. Findings are **sample-specific trends**, not estimates for the full European data labour market.

## 2. Required skills versus mentions

The extraction rules search entire descriptions. A mention might appear in a company overview, an optional qualification or a list of technologies used internally. The reported counts should therefore be called *job descriptions mentioning the skill*. A future model could classify required/preferred/contextual mentions using labelled sections and human evaluation.

## 3. ESCO semantic coverage

Vendor tools do not always have a suitable one-to-one ESCO concept. Assigning invented URI mappings would reduce trustworthiness. The current solution maps only reviewed exact preferred labels and keeps unmatched technologies as explicit tags. Its coverage can be improved through a curated concept crosswalk and manual semantic review, with mappings versioned independently from job ingestion.

## 4. Curriculum completeness

One verified catalog course has limited evidence, and the available syllabi vary in detail and academic period. Some classroom activities or practical tools may not be named in a syllabus. A zero match is only a **request for additional curriculum review**, not proof of an educational gap. Interviews with instructors and updated teaching materials would help validate course coverage.

## 5. Current operational maturity

The replay-safety correction and normal single-writer lock cycle were tested in AWS. However, simultaneous lock contention, stale-lock recovery, scheduler delivery and the final post-patch workflow error path remain unverified. The CloudWatch alarm was configured without outgoing notifications. The project is a strong course prototype but should not be described as a fully managed production service.

## 6. Optimization assumptions

Workshop topics and teaching hours were designed for a scenario exercise, not obtained from an official Corvinus plan. The objective counts observed technology mentions targeted by a plan. It does not model skill proficiency, teaching quality, prerequisite knowledge, or whether students could meet a job's whole set of requirements. Alternative job samples and costs could change the ranking.

## 7. Data provenance and changing snapshots

The verified 29 November 2026 workflow left 3,026 distinct source job IDs in the cumulative master, of which 115 were preliminary data-role candidates. The final Parquet snapshot contains 37 extraction-rule rows (35 observed skills) using the 115-candidate denominator. Earlier 106- and 110-candidate counts are historical only. Every figure must identify its cohort and snapshot date. Reproducibility requires the raw batches, reference versions, SQL and pipeline code from the corresponding analysis.

## Prioritized future improvements

1. Build a labelled evaluation dataset for extraction precision, recall and requirement-context classification.
2. Expand the reviewed ESCO crosswalk and capture alternative language labels carefully.
3. Improve job relevance, country, remote, seniority and job-type classification; add a second job source to reduce dependence on Arbeitnow.
4. Obtain complete syllabus evidence and verify interpretations with course instructors.
5. Add versioned, run-specific curated outputs and automatic snapshot creation, instead of mutating only `latest/` files.
6. Replace the simple S3 lock with a more robust distributed lease/fencing design if the system moves beyond a classroom prototype.
7. Add automated Glue table refresh, end-to-end integration testing, monitoring notifications and a realistic production cost analysis.
8. Include student learning outcomes, prerequisites and measured workshop effectiveness before making curriculum decisions.

The immediate project priority is not to add every possible feature, but to **validate the existing pipeline, preserve evidence, and explain its limitations clearly**.

# Provenance: optimization scenarios — 29 November 2026

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../docs/07_decision.md).


The ten scenario results in `optimization_both_objectives_115jobs_20261129.csv` were transcribed from the project author's Amazon Athena query output shared in the conversation on 29 November 2026. They are **not a directly downloaded Athena CSV**. The query was `sql/11_refresh_optimization_both_objectives.sql`, operating on the live `sg_js_latest`, `sg_review_priorities` and `sg_module_options` data at that time.

**Population:** 115 preliminary title-matched job advertisements; 112 had a detected skill. **Model:** six illustrative workshop modules, 63 nonempty combinations, five budgets (8–16 h), two objectives, no per-module skill weights, no pedagogical outcome model. `links_targeted` counts distinct (`job_id`, `skill_name`) pairs, while `jobs_reached` counts distinct advertisements with at least one selected technology. Only `SPECIFIC_TECHNOLOGY` skills with `NEEDS_CURRICULUM_REVIEW` status are eligible for optimization.

The result has not yet been saved as an AWS Parquet snapshot. Do not treat this CSV as a frozen AWS extraction or evidence of long-term employer trends.

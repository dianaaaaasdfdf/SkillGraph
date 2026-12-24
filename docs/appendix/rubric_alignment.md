# 17 — Assignment requirements and where the evidence appears

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../10_limitations_rubric.md).


This traceability table follows the wording of the supplied **Final project** brief. It distinguishes implemented evidence from work that still needs to be attached before GitHub submission.

| Requirement from the brief | Where it is documented | Evidence/status |
|---|---|---|
| Business problem / use case | `README.md`, `docs/01_business_case.md` | Written, linked to observed skill-demand problem |
| Stakeholders and specific value | `docs/01_business_case.md` | Student, curriculum designer and career-adviser benefits explained |
| Architecture and cost | `docs/03_architecture.md`, `architecture/*.mmd`, `docs/09_costs.md` | Architecture described; cost assumptions drafted; measured Lambda, S3 storage and one Glue crawler run recorded |
| At least three KPIs, references and measurement logic | `docs/06_kpis_and_results.md`, `sql/02_*`, `sql/05_*` | Five measures described with formulas; 115-candidate final cohort measured and snapshotted |
| Implementation, code, results and interpretation | `src/`, `sql/`, `docs/04_implementation.md`, `docs/07_optimization.md`, `results/` | Tested Python and Athena; final Step Functions ingestion/extraction payloads and Parquet snapshot checks recorded |
| Evidence of future re-runs | `docs/08_operations.md`, `docs/10_reproducibility.md`, `docs/appendix/validation_protocol.md` | Live incremental updates and replay tested; post-patch two-step workflow succeeded on 29 November; full task-output evidence recorded; disabled EventBridge Scheduler has not been verified delivering a scheduled run |
| Cleaning/transformation and API call frequency | `docs/02_data_sources.md`, `docs/04_implementation.md`, `docs/05_data_quality.md` | Max five API pages per live run, hash-based change detection, explicit skill rules |
| SQL/Glue integration | `docs/03_architecture.md`, `sql/` | Four source families cataloged; SQL integration and joins tested |
| Synthetic data and GenAI prompts | `docs/02_data_sources.md` | No synthetic analytical datasets used. Hypothetical workshop durations are assumptions, not generated training records; no data-generation prompt required |
| GitHub Markdown submission | Entire repository | Public repository created; root-level organization and documentation reviewed |
| Add instructors as contributors/collaborators | GitHub repository settings | **Pending.** Use the emails in the original assignment brief when inviting the lecturers |
| 8-minute slideshow in Moodle | Separate presentation deliverable | Deferred, not part of this GitHub update |

## Strong explanations for oral examination

1. **Why these three sources?** Jobs capture observed employer vocabulary, ESCO supplies stable semantic identifiers, and syllabus evidence connects the findings to a specific university programme.
2. **Why is this not a complete European market statistic?** Only the first five API pages are collected on each run. Job-title filtering, geographic coverage, language and timing influence the sample.
3. **Why not use all 13,939 ESCO concepts for substring matching?** Short/ambiguous words cause false positives. A smaller reviewed dictionary produces more inspectable relationships; unmatched commercial products remain technology tags.
4. **What is the main KPI limitation?** A phrase found in a description is not always mandatory. A missing syllabus phrase does not prove that a technology is not taught.
5. **Why multiple optimization objectives?** Maximizing distinct job-skill mentions and maximizing unique job reach value different outcomes; the 12-hour scenario yields different plans.
6. **How is the pipeline reusable?** Live ingestion persists new/changed job records, Lambda extraction overwrites latest curated outputs, Glue/Athena provide reusable schemas/views, and historical Parquet results can be frozen. Unattended scheduling is not yet verified.

This file is an **internal submission-quality check**. The final public README should contain concise highlights rather than copying this table in full.

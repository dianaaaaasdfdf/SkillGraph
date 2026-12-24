# November implementation and project requirements

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../10_limitations_rubric.md).


This table summarises the November implementation against the project requirements. It is retained as historical context.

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
| Data provenance and hypothetical scenarios | `docs/02_data_sources.md` | No synthetic analytical datasets used. Hypothetical workshop durations are assumptions, not generated training records; no generated analytical dataset |
| GitHub Markdown submission | Entire repository | Public repository created; root-level organization and documentation reviewed |

# Results and execution evidence

The files in this folder document the final scheduled AWS run on 24 December 2026. The HTML dashboard is the original generated file. The report and run history contain the actual aggregate results, timestamps, trigger names and status. I removed the private batch, query and scheduler delivery identifiers before sharing the JSON files.

| File | What it shows |
|---|---|
| [dashboard.html](dashboard.html) | The generated dashboard. Download and open it in a browser. |
| [final_report.json](final_report.json) | Full results of the final multi-source run |
| [run_history.json](run_history.json) | Recorded workflow and S3 run history |
| [execution_history.csv](execution_history.csv) | Manual, intentional failure and scheduler test executions |
| [scheduler_console_evidence.md](scheduler_console_evidence.md) | Daily schedule and monitoring configuration |
| [kpis.csv](kpis.csv) | KPIs with source or job-group denominators |
| [cross_source_demand.csv](cross_source_demand.csv) | Skill demand comparison across the two sources |
| [skill_demand.csv](skill_demand.csv) | Detailed skill rankings |
| [technology_cooccurrence.csv](technology_cooccurrence.csv) | Technologies mentioned together |
| [workshop_scenarios.csv](workshop_scenarios.csv) | All six time limits and both objectives for the analysed job groups |
| [snapshot_change.csv](snapshot_change.csv) | Changes between the two recent primary snapshots |
| [unmapped_provider_tags.csv](unmapped_provider_tags.csv) | EuroJobs tags that were not matched to the skill dictionary |
| [source_exports_provenance.json](source_exports_provenance.json) | Original file hashes and information about removed private identifying fields |

The CSV files in this folder are derived from the exported JSON report. I also ran [six separate Athena checks](../docs/12_athena_validation.md) on the same saved batch. Their results are in [athena_validation/](athena_validation/): four original Athena CSVs and two tables transcribed from screenshots. They are not additional automated report files. Access to the underlying fact data requires authorisation in AWS; the first screenshot shows the batch identifier, not credentials.

## Historical results

- [historical/](historical/) contains the 115-advertisement analysis from 29 November, including the transcribed optimization results.
- [final_run/](final_run/) contains the documented November workflow execution and snapshot checks. Its name refers to the final run of the earlier version, not December.
- [manual_review/](manual_review/) contains the preliminary November review sample.
- The root-level files with `20261129` in their names and the older manual review template also belong to the November version.

I retained these records to show the earlier implementation. Their counts and methods should not be mixed with the December results.

See [KPI analysis](../docs/06_kpis_results.md) and [optimization](../docs/07_decision.md) for the interpretation of the results.

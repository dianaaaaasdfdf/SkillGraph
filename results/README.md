# Evidence and results

This directory contains aggregate observations exported after the final scheduled AWS run on 24 December 2026. `dashboard.html` is the generated HTML copied byte for byte. `final_report.json` and `run_history.json` retain the measured aggregates, times, trigger names and status, with internal batch/query/delivery identifiers removed. Derived CSVs split the report into reusable source- and cohort-specific tables. See `source_exports_provenance.json` for hashes of the private originals and exact redacted key names. To independently review the SQL, use original authorised S3 batch ID and inputs; it is not publicly provided.

- `cross_source_demand.csv`: separate source demand shares; do not pool.
- `kpis.csv`: source/cohort denominators, detection, documented and review shares.
- `skill_demand.csv`, `technology_cooccurrence.csv`: full ranks and pair associations.
- `workshop_scenarios.csv`: all 6 budgets × 2 objectives per recorded cohort, not just selected optimum.
- `snapshot_change.csv`: two short-interval primary snapshots; not a time series trend.
- `unmapped_provider_tags.csv`: provider tags not mapped to canonical taxonomy.
- `execution_history.csv`: manual, intentionally failed and scheduler test runs.
- `historical/`: 29 November reported 115-ad cohort (optimization CSV transcribed from Athena output, not raw downloaded export), different method, included only as earlier project context.

Read the detailed interpretation and limitations before using results. No raw job text, private documents, or account-specific AWS execution identifiers are published.

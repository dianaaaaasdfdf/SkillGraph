# Athena SQL execution order (one statement per Run)

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](README.md).


Athena will reject a pasted script containing multiple standalone SQL statements. **Copy and run one statement at a time.**

**First-time deployment** after six Glue tables exist:

1. `02_three_source_comparison.sql` → creates `sg_final_skill_comparison`.
2. `05_review_priorities.sql` → creates `sg_review_priorities`.
3. First `CREATE VIEW` statement only in `03_optimization_12h.sql` → creates `sg_module_options`. Ignore the optional demonstration SELECT below it or run separately.
4. `11_refresh_optimization_both_objectives.sql` → returns 10 budget/objective scenarios, no table creation.
5. `10_validate_final_cohort.sql` or other sample validation SELECTs, one statement at a time.
6. `12_snapshot_skill_comparison_115jobs.sql` and `13_snapshot_optimization_115jobs.sql` → **CTAS; destinations must be new and empty**. Do **not** rerun with identical table/prefix names.
7. `16_verify_both_frozen_snapshots.sql` → validation after the two CTAS operations, separated if the file contains several statements.

The **frozen 29 November 2026 outputs already exist in the original AWS account**. These scripts are for a fresh deployment or explicitly versioned future run.

# Manual review working area

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../../docs/05_quality.md).


Use [`sql/17_manual_review_stratified_30.sql`](../../sql/17_manual_review_stratified_30.sql) to export 30 actual link records from Athena. Add the three blank human-review columns from `manual_review_115jobs_template.csv` to the export and label them as described in [Chapter 25](../../docs/appendix/manual_validation_method.md).

**No labelled observations are included yet.** Do not infer accuracy from this blank template. If publishing publicly, avoid uploading full descriptions, contact information, or extensive third-party copyrighted text.

## 29 November exported sample

The exported 30-row sample has been provisionally reviewed from short snippets, without independent full-posting verification. See `assistant_prelabelled_30_20261129.csv`, `assistant_preview_summary.json`, and `docs/26_manual_skill_review_findings.md`. Use `manual_review_115jobs_for_confirmation.csv` to enter confirmed labels.

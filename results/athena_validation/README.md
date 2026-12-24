# Manual Athena validation results

I ran these six queries on 24 December 2026 using the fact table from the final scheduled multisource execution. The original automated results remain in the parent folder.

| Query | File | Provenance |
|---|---|---|
| 1 | [Integrated data validation](01_integrated_data_validation_transcribed.csv) | Transcribed from the three visible Athena rows |
| 2 | [Cross-source demand](02_cross_source_skill_demand.csv) | Original Athena CSV export |
| 3 | [Curriculum alignment](03_curriculum_alignment_transcribed.csv) | Transcribed from the two visible Athena rows |
| 4 | [Curriculum review priorities](04_curriculum_review_priorities.csv) | Original Athena CSV export |
| 5 | [Skill co-occurrence](05_skill_cooccurrence.csv) | Original Athena CSV export |
| 6 | [Workshop optimization](06_workshop_optimization.csv) | Original Athena CSV export |

The original, unmodified result screenshots are in [evidence/athena](../../evidence/athena/). I used 54 and 300 as the source denominators in the snapshot. See my [analysis and interpretation](../../docs/12_athena_validation.md) and [SQL files](../../sql/validation_20261224/).

The queries show associations in a single snapshot. The curriculum coverage check includes all recognized skills; the original technology-only coverage KPI is separate.

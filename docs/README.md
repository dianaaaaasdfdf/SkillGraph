# SkillGraph documentation

The main [README](../README.md) is a short overview of the use case, pipeline and results. The chapters below provide the implementation details and evidence required by the Large-Scale Data Architectures project.

| Chapter | Focus | Main question answered |
|---|---|---|
| [01 — Business case and stakeholders](01_business_case.md) | Problem and target users | What decision does SkillGraph support? |
| [02 — Data sources](02_data_sources.md) | Arbeitnow, ESCO, Corvinus | Why use three sources, and how are they refreshed? |
| [03 — AWS architecture](03_architecture.md) | S3, Lambda, Glue, Athena, Step Functions | What are the services and data flow? |
| [04 — Implementation](04_implementation.md) | Ingestion, extraction, schemas and SQL | What code ran and why? |
| [05 — Quality and validation](05_data_quality.md) | Duplicates, mappings, limits | How do we know the records are reliable? |
| [06 — KPIs and results](06_kpis_and_results.md) | Definitions and measured outcomes | What did the final data show? |
| [07 — Optimization](07_optimization.md) | Module options, constraints and objectives | How was the teaching-time decision modeled? |
| [08 — Operations and monitoring](08_operations.md) | Scheduling, retries, controls | Can it run again and how are failures detected? |
| [09 — Cost analysis](09_costs.md) | Measured consumption and price scenarios | What would it cost at an assumed frequency? |
| [10 — Reproducibility](10_reproducibility.md) | S3 inputs, deployment and query order | Can another student reconstruct the work? |
| [11 — Limitations and future work](11_limitations.md) | Sampling, semantics and governance | What should not be concluded? |
| [12 — Sources and references](12_references.md) | Official data and AWS documentation | Which sources support the design? |

[**Technical appendix**](appendix/README.md) contains the detailed data dictionary, the final run output, query validation, manual skill review and workflow audit. This separates the main explanation from the evidence behind it.

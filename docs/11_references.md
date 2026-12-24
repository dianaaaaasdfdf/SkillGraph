# 11. References, attribution and GenAI disclosure

## Data sources and KPI foundations

1. Arbeitnow. *Job Board API*. https://www.arbeitnow.com/blog/job-board-api . Live endpoint: https://www.arbeitnow.com/api/job-board-api . Actual observations 24 December 2026. Used for primary job title cohort, description-skill detection and demand indicators.
2. EuroJobs.ai. https://eurojobs.ai . Live API endpoint used and tested by the project: https://eurojobs.ai/api/v1/jobs . Actual observations 24 December 2026. Used for secondary canonical provider-tag counts, country and seniority cohorts. Access conditions should be verified before scaling or redistributing.
3. European Commission. *European Skills, Competences, Qualifications and Occupations (ESCO)*. https://esco.ec.europa.eu/en/about-esco/what-esco and https://esco.ec.europa.eu/en/use-esco/download . Frozen English reference previously identified as version 1.2.1 (not independently established by CSV), 13,939 concepts; source manifest in `reference/`. The Commission's common terminology motivates the canonical mapping; coverage ratios are the project's own definitions.
4. Corvinus University of Budapest. *Subject catalogue and programme information*. https://www.uni-corvinus.hu/subjects/ . Availability tests 24 December 2026. Authorised Corvinus course metadata and materials (course codes/filenames, periods, approved evidence locations in `src/source_registry.json` and `reference/`). Private original documents excluded. Provides curated course skill evidence for documented/review metrics.
5. Jaccard, P. (1901). *Étude comparative de la distribution florale dans une portion des Alpes et du Jura*. Bulletin de la Société Vaudoise des Sciences Naturelles, 37, 547-579. Jaccard intersection-over-union is the descriptive similarity coefficient used for technology co-occurrence.
6. Budgeted maximum coverage formulation: Khuller, S., Moss, A. and Naor, J. (1999). *The budgeted maximum coverage problem*. Information Processing Letters, 70(1), 39-45. https://doi.org/10.1016/S0020-0190(99)00031-9 . The small SkillGraph instance is solved exactly by enumeration with distinct-ad or distinct-pair objective and a two-workshop cap, not by using this paper's algorithm.
7. Project-specific KPI formulas and evidence: [06_kpis_results.md](06_kpis_results.md), [07_decision.md](07_decision.md), final live report and run history. The percentages of detected links, documented technologies, opportunity reach and early-career share are transparent operational definitions, not published employment or education standards.

## Architecture and pricing documentation

- AWS Lambda: https://docs.aws.amazon.com/lambda/latest/dg/welcome.html
- AWS EventBridge Scheduler: https://docs.aws.amazon.com/scheduler/latest/UserGuide/what-is-scheduler.html
- AWS Step Functions: https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html
- Amazon Athena partition projection: https://docs.aws.amazon.com/athena/latest/ug/partition-projection.html
- AWS Glue Data Catalog: https://docs.aws.amazon.com/glue/latest/dg/catalog-and-crawler.html
- Amazon S3: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html
- CloudWatch alarms: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html
- Official AWS pricing references: [09_costs.md](09_costs.md)
- pypdf: https://pypdf.readthedocs.io/ . Vendored package with its original license under `src/pypdf/LICENSE`.

## AI-assisted development and synthetic data

No generated or synthetic job advertisements, course syllabuses or ESCO records were used to calculate the actual final results. The primary/secondary feeds came from real live APIs; course evidence originated from actual course material and project-curated metadata. The project's 21 workshop portfolios derive from six hypothesized workshop modules and assumed durations, explicitly labelled decision scenarios rather than real education programmes.

GenAI assisted implementation, debugging, test fixture examples, documentation and visual presentation development. Synthetic records are restricted to software unit tests (small invented identifiers, titles, tags and approval hashes in `tests/`); they never enter the AWS analytical dataset or the reported KPIs. The exact test inputs are in those Python files. No synthetic analytical dataset generation prompt is applicable. The project author should review all code, evidence and interpretation, and comply with the course's AI disclosure requirements. 

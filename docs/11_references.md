# 11. References and use of GenAI

## Data sources and methods

1. Arbeitnow. *Job Board API*. https://www.arbeitnow.com/blog/job-board-api . Live endpoint: https://www.arbeitnow.com/api/job-board-api . Actual observations 24 December 2026. Used for primary job title cohort, description-skill detection and demand indicators.
2. EuroJobs.ai. https://eurojobs.ai . Live API endpoint used and tested by the project: https://eurojobs.ai/api/v1/jobs . Actual observations 24 December 2026. Used for secondary canonical provider-tag counts, country and seniority cohorts. Access conditions should be verified before scaling or redistributing.
3. European Commission. *European Skills, Competences, Qualifications and Occupations (ESCO)*. https://esco.ec.europa.eu/en/about-esco/what-esco and https://esco.ec.europa.eu/en/use-esco/download . Frozen English reference previously identified as version 1.2.1 (not independently established by CSV), 13,939 concepts; source manifest in `reference/`. I used ESCO to standardise skill names. The coverage ratios were defined for this project.
4. Corvinus University of Budapest. *Subject catalogue and programme information*. https://www.uni-corvinus.hu/subjects/ . Availability tests 24 December 2026. Authorised Corvinus course metadata and materials (course codes/filenames, periods, approved evidence locations in `src/source_registry.json` and `reference/`). Private original documents excluded. Provides curated course skill evidence for documented/review metrics.
5. Jaccard, P. (1901). *Étude comparative de la distribution florale dans une portion des Alpes et du Jura*. Bulletin de la Société Vaudoise des Sciences Naturelles, 37, 547-579. I used the Jaccard coefficient (intersection divided by union) to measure how often two technologies appear together.
6. Budgeted maximum coverage formulation: Khuller, S., Moss, A. and Naor, J. (1999). *The budgeted maximum coverage problem*. Information Processing Letters, 70(1), 39-45. https://doi.org/10.1016/S0020-0190(99)00031-9 . The workshop problem uses a similar coverage idea. I solved my small set of possible options by checking every feasible combination instead of using the paper's algorithm.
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

## AI assistance

I used AI to help develop the pipeline, understand AWS errors and analyse the results during implementation. I ran the scripts and queries in AWS, shared the console outputs with AI and used its suggestions to update the project.

AI helped me with:

- Planning the AWS architecture and adding the EventBridge scheduler.
- Drafting and refining Python and SQL code for job collection, data cleaning, skill matching, syllabus extraction and Athena integration.
- Troubleshooting deployment, source access and execution errors.
- Reviewing the skills extracted from job advertisements and identifying tags that still needed to be mapped.
- Analysing the KPI results and comparing different workshop combinations.
- Preparing software tests, structuring the GitHub documentation and explaining the results.

I tested the updated pipeline in my AWS learner lab, checked the scheduled executions and exported the actual results used in this project. After the final execution, I used AI to help draft six validation queries, ran them myself in Athena and used the returned results to check the analysis. I saved the actual screenshots and four original CSV exports. Two small result tables were transcribed from their screenshots. The final job-market analysis uses real job advertisements, course evidence and the ESCO reference. I did not use AI to generate a synthetic analytical dataset.

The workshop topics and teaching-hour budgets are hypothetical scenarios defined for the decision model. Small fictional examples were also used in the software unit tests, but these were not included in the live data or KPI calculations.

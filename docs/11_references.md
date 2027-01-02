# 11. References and AI assistance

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

I used ChatGPT as an assistant throughout this project. I want to be transparent about the parts where it helped me, especially because my focus was building a working data architecture and understanding the results.

| Area | How I used AI |
|---|---|
| AWS deployment (`pilot.py`) | I used AI to help write the Boto3 script that creates and updates Lambda, Step Functions, Scheduler and monitoring. These operations could also be done manually in the AWS console. I ran the commands in my Learner Lab and checked the results. |
| Course integration (`sources.py`) | I relied on AI to draft and maintain much of this file, including the public syllabus checks, private PDF/DOCX/Markdown processing, new course registration and hash-based approval logic. I supplied available course materials and tested the workflow in AWS. |
| GitHub and documentation | AI helped organise the repository, improve the documentation and make the technical explanation clearer. |

### Real examples

- **Public syllabus access:** During testing, several official course pages returned HTTP 404, unavailable messages or redirected to university sign-in. AI helped me understand why a login page was not a valid PDF and implement document checks and an authorised private S3 fallback. I did not bypass authentication. The tested public retrieval still returned zero valid detailed PDFs.
- **New course onboarding:** I wanted to add a subject without editing Lambda every time. AI helped implement S3-based course registration and approval tied to the document hash. I tested it using Machine Learning in Practice I: nine private documents were processed, and one reviewed skill was added in a later successful run.
- **CloudShell syntax error:** I entered a Python statement directly into Bash and received a syntax error. AI explained the difference between shell commands and Python code, and guided me through checking the deployment. The later manual pipeline run succeeded.
- **GitHub formatting:** AI helped reformat the compact deployment code for readability. 

The examples above describe actual project troubleshooting and development; they are not claims that AI independently ran AWS or verified all source data.

### Data and AI-generated inputs
I initially downloaded ESCO skills dataset named "skills_en.csv" and I needed JSONL format to make the analyzing process easier. Here is the prompt I used :
Convert the uploaded ESCO skills_en.csv dataset into JSONL format using Python. Remove duplicate skill concepts based on concept Uri, preserve the original skill labels and identifiers, and report the number of records before and after deduplication. Save the output as SkillGraph_esco_reference.jsonl and provide a reusable Python conversion script.

Also, in the very beginning I tried to use just syllabus files I have so i also uploaded them into ChatGPT and the prompt:
Use the uploaded Corvinus course materials to create a structured curriculum skill evidence dataset.
Extract documented skills and course topics. Include the course code, course name, skill phrase, original document filename, page number and evidence section. Check course membership against the Data Science in Business curriculum. Distinguish documented topics from skills that are not explicitly supported by the available material. Do not invent missing evidence.Save the dataset as SkillGraph_course_skill_evidence_v2_verified.jsonl.

Skill matching is rule-based, using regular expressions and canonical labels, and the analytics use Python and SQL. There is no generative AI call in the deployed processing pipeline.

Small fictional records are used only in software tests. The workshop options and hours are hypothetical planning inputs, not measured teaching outcomes. I did not use AI to generate the live job advertisements, course evidence or reported KPI values.

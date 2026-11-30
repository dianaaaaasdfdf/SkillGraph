SkillGraph — University-to-Job-Market Intelligence
AWS data engineering project · Large-Scale Data Architectures · BSc Data Science in Business  
Corvinus University of Budapest · Evidence snapshot: 29 November 2026
University courses and job advertisements do not describe skills in the same way. Job postings may request SQL, Databricks or dbt, while a syllabus describes broader topics such as database systems or data pipelines. I developed SkillGraph to bring these sources together, measure the skills mentioned in a sample of data-related jobs, and explore which additional learning topics would be most useful under a limited teaching-time budget.
The project combines a live jobs API, the European Commission's ESCO skills classification, and documented Corvinus curriculum evidence. AWS Lambda handles ingestion and skill extraction, S3 stores data, Glue catalogs it, and Athena calculates demand, coverage, co-occurrence and workshop optimization. The analysis is a decision-support prototype: it does not measure the entire European job market or prove that a skill is missing from teaching.
Contents
Business problem
Stakeholders and value
Data sources
AWS architecture
AWS cost analysis
KPIs and metric definitions
Implementation and transformations
Results and interpretation
Proof of repeatable execution
Limitations and future improvements
How to reproduce
GenAI use and synthetic-data disclosure
References
![SkillGraph — AWS architecture](architecture/skillgraph_architecture.png)
Figure 1. Main data flow from three sources to curriculum insights. Glue catalogs data; the two Lambda functions perform transformations. The daily EventBridge schedule exists but is disabled. Editable diagram · Architecture details
Results from the final run
The final successful AWS Step Functions execution took place on 29 November 2026. It collected a fresh API batch, updated the persistent job master and ran skill extraction. Athena results and the two final Parquet snapshots were verified using the same 115-job analytical cohort.
Pipeline / analysis measure	Verified result
Total job records stored across runs	3,026
Jobs in final live API batch	1,464
New / updated / unchanged records in that batch	150 / 665 / 649
Preliminary data-related job candidates	115
Candidate jobs with at least one identified skill	112
Distinct job–skill relationships	680
Skills observed in candidate jobs	35 of 37 detection rules
Verified course catalog / syllabus topic records	9 / 71
Curated course–skill evidence links	18 across 7 courses
Orphaned / duplicate job–skill relationships	0 / 0
![Observed demand for selected skills](figures/job_skill_demand_115jobs.png)
Skill detection coverage: 112 / 115 = 97.4%. This means the dictionary found at least one skill in 112 descriptions; it is not a precision or recall score. Quality methods · Run evidence
Which technologies appeared most often?
Skill or technology	Job mentions	Share of 115 candidates	Course evidence
Python	83	72.2%	Related syllabus topic
SQL	69	60.0%	Direct syllabus topic
Machine Learning	40	34.8%	Direct syllabus topic
Databricks	31	27.0%	Further review needed
Apache Spark	30	26.1%	Further review needed
Azure	25	21.7%	Further review needed
Git	24	20.9%	Further review needed
dbt	23	20.0%	Further review needed
The denominator is the 115 preliminary title-filtered vacancies, not all 3,026 stored jobs. One advertisement can mention multiple tools, so percentages do not sum to 100%. “Further review needed” means the current, limited evidence did not match a specific course phrase, not that the university does not teach the skill. Full ranking · Definitions and SQL
From skill demand to curriculum decisions
I defined six illustrative workshop options, each with an assumed duration of three to five hours. An exact Athena query evaluates all 63 nonempty combinations and tests budgets of 8, 10, 12, 14 and 16 hours under two different goals: maximize unique job–skill relationships targeted, or maximize jobs reached.
Under a 12-hour budget, maximizing skill-mention coverage selects:
Proposed workshop	Hours	Technologies

Lakehouse Engineering	5	Databricks, Apache Spark, Azure
Analytics Engineering	4	dbt, Git, Airflow
Cloud Data Warehouses	3	Snowflake, BigQuery, Google Cloud
Total	12	9 target technologies
![Teaching-hour budget sensitivity](figures/optimization_budget_sensitivity.png)
This plan targets 199 distinct job–skill mentions across 67 jobs. Maximizing unique job reach instead selects a different plan: 186 mentions across 73 jobs. The second plan reaches six more advertisements but addresses 13 fewer observed skill mentions. These are modelled curriculum options, not a claim that students can master nine technologies in 12 hours. Method, overlap handling and sensitivity analysis · All 10 scenarios
Data sources and why they are different
Source	Role in the project	Update approach
Arbeitnow public jobs API	Real job titles, descriptions and job IDs	Lambda reads up to five API pages per live run; tested manually
ESCO v1.2.1	Standard concept identifiers for suitable skill labels	Versioned English CSV / JSONL in S3
Corvinus course documents	Documented topics, source files and syllabus page references	Manually reviewed and updated when documents change
The 37 extraction rules do not claim to cover all 13,939 ESCO reference concepts. Product names without a suitable validated concept remain separately labelled technology tags, avoiding arbitrary ESCO mappings. Data sources and quality
What runs automatically, and what does not?
Tested in AWS: two Python 3.12 Lambda functions; incremental job ingestion with SHA-256 change detection, dry-run replay and a single-writer S3 lock; S3 raw/clean/curated outputs; Step Functions running ingestion then extraction; Glue/Athena integration; CloudWatch logs and failure alarm.
Manually operated in the final project: uploading/verifying syllabus data, running Glue crawlers, creating Athena views and saving versioned Parquet snapshots. The EventBridge daily schedule was configured but left disabled. The deployed state machine also does not validate every possible application-level failure response, so fully unattended operation is not claimed. Implementation · Operations
Project contents
Folder	Contents
`src/`	Deployed ingestion/extraction Lambda source, ESCO preparation, review helper
`data/`	Versioned ESCO reference, verified course-input files and source manifests
`sql/`	Athena views, validation queries, co-occurrence, optimization and CTAS snapshots
`workflows/`	Sanitized deployed Step Functions definition and documented hardening proposal
`architecture/`	Readable architecture figure and editable Mermaid diagram
`results/`	Frozen 115-job aggregate outputs, run evidence, data-quality review
`evidence/screenshots/`	Selected AWS console evidence (identifying headers cropped)
`docs/`	Business case, data methods, architecture, KPIs, costs and reproduction guide
Documentation index · Reproduce the pipeline · Technical appendix
Reproducibility and boundaries
The repository includes the code, reference inputs, SQL, dated outputs and workflow definition so another student can inspect or rebuild the logic in an AWS account. It does not include credentials, the complete third-party job feed or all original syllabus PDFs. A new live API call is not expected to reproduce the exact job counts observed on 29 November. The final Athena snapshots are preserved as dated evidence in the AWS project account; summary files and source paths are documented here.
Run `python tests/validate_repo.py` to check the packaged inputs and recorded results without using AWS. Follow the deployment guide for a new AWS environment; it includes the required S3 prefixes, Glue tables and SQL execution order. The sample was selected using job-title rules from a limited number of API pages, and the 30-link excerpt review found one clear semantic false positive. These constraints remain important when interpreting the findings. Limitations · Sources
---

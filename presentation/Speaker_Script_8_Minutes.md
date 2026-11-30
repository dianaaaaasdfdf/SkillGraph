# SkillGraph — 8-minute speaking script

**Target:** about 8 minutes at a measured speaking pace. Speak from the points rather than reading every sentence word-for-word. Ten presentation slides; any Q&A happens afterward.

## Slide 1 — Introduction (suggested 40 seconds)

Good afternoon. My project is called SkillGraph: University-to-Job-Market Intelligence. The idea is to explore how the technical skills mentioned in current job advertisements compare with topics documented in our university courses. I built a serverless AWS pipeline that brings together three real data sources, extracts skill mentions, and uses SQL to support a small curriculum-planning decision. The result is not a claim that the university teaches the wrong things. It is a transparent method for identifying topics worth reviewing.

## Slide 2 — Problem and value (suggested 42 seconds)

The problem is that employers and universities use different language. Employers often list concrete tools such as Databricks or dbt, while syllabi describe methods such as data warehousing or data modelling. The two sides also change at different speeds. This makes it hard for a student or course coordinator to know which skills are becoming relevant and where the curriculum already provides evidence. SkillGraph offers a repeatable way to compare them and identify topics for further review.

## Slide 3 — Data sources (suggested 43 seconds)

I used three real sources. The first is the Arbeitnow job-board API, which the ingestion Lambda calls live, following pagination for at most five pages. The second is ESCO, the European Commission’s skills classification, giving us standardized identifiers where suitable concepts exist. The third is verified course evidence from Corvinus, covering nine courses and 71 documented topic records. These sources are deliberately updated differently: job data changes frequently, while ESCO and course material are maintained as versioned references.

## Slide 4 — Architecture (suggested 54 seconds)

This is the architecture. AWS Step Functions first invokes the ingestion Lambda, then the skill-extraction Lambda. The ingestion function gets an API batch, deduplicates jobs, compares them with an S3 master, and saves raw and cleaned data. The second Lambda reads the analytical job descriptions, ESCO reference and course evidence, then writes matched relationships into S3. Glue crawlers register these datasets and Athena performs the integration and optimization with SQL. Glue and Athena snapshot creation are on-demand steps, not part of the two-function workflow. We also kept a read-only replay mode for safe testing.

## Slide 5 — Ingestion and reliability (suggested 49 seconds)

The final live run shows that the project works beyond one-time collection. The API returned 1,464 valid unique records. Compared with the existing S3 master, 150 were new, 665 had changed, and 649 were unchanged. That left 3,026 unique job IDs stored overall. Changes are tracked using a SHA-256 fingerprint of important job fields. We also tested that replay mode does not overwrite production data and observed the conditional S3 lock being acquired and released during live ingestion. Full concurrent-run stress testing remains a limitation.

## Slide 6 — Transformation and quality (suggested 52 seconds)

The first filter identifies 115 preliminary data-related advertisements from the stored master. The extractor applies 37 transparent rules; 112 of those jobs contained at least one matching skill. This generated 680 job–skill relationships. In Athena, we checked their keys and found zero orphan links and zero duplicate job–skill pairs. The course side produced 18 matched evidence links across seven courses. One important caution is that detection coverage is not accuracy. A 30-excerpt spot review found one clear false positive, and many valid mentions were not mandatory hiring requirements.

## Slide 7 — Demand KPIs (suggested 54 seconds)

Here are the current results for 115 candidate jobs. Python was mentioned in 83 advertisements, or 72.2 percent, and SQL in 69, or 60 percent. Machine Learning appeared in 34.8 percent. Databricks and Apache Spark appeared in about one quarter of the sample. We then joined these mentions with the reviewed course evidence. Some skills, such as SQL and Machine Learning, have direct documented matches. Others, including Databricks and Spark, need curriculum review. That label means we have not found matching evidence in the available source documents, not that Corvinus definitely does not teach them.

## Slide 8 — Optimization method (suggested 47 seconds)

To move beyond ranking technologies, I built a small optimization model. It contains six possible workshop packages, with assumed hours and technology topics. For example, Lakehouse Engineering combines Databricks, Spark and Azure, because these frequently appear together. Athena enumerates all 63 nonempty combinations and tests five possible hour budgets. The primary objective maximizes distinct targeted job–skill links; the alternative maximizes how many unique advertisements mention at least one selected technology. Shared technologies are counted only once. All workshop durations are illustrative, not official university teaching plans.

## Slide 9 — Recommendation and sensitivity (suggested 54 seconds)

For a hypothetical 12-hour budget, the primary objective selects Lakehouse Engineering, Analytics Engineering and Cloud Data Warehouses. Together they target 199 distinct job–skill links across 67 candidate jobs. If we instead maximize job reach, the best combination changes to Lakehouse, Cloud Warehouses and ML Development Tools. That reaches 73 jobs but targets only 186 skill links. So the primary plan addresses 13 more distinct skill mentions, while the alternative touches six more advertisements. The recommended package also changed when we refreshed the sample from 106 to 115 jobs, so I treat it as a scenario result, not a permanent curriculum conclusion.

## Slide 10 — Conclusion (suggested 45 seconds)

Overall, SkillGraph demonstrates a real three-source data pipeline that can run again, not just a one-time report. The last end-to-end workflow finished successfully in about 12.7 seconds, and both analytical snapshots are preserved. With measured Lambda duration and an illustrative monthly workload, the cost scenario is small, but it is not a complete AWS bill. The strongest limitation is interpretability: job descriptions may mention technologies without requiring them, and missing syllabus evidence is not proof of missing teaching. My recommendation is therefore to use SkillGraph as evidence to guide further curriculum review. Thank you.

## References and numerical conventions

- Source systems: Arbeitnow Job Board API; European Commission ESCO classification; supplied Corvinus course evidence.
- AWS evidence: successful Step Functions execution on 29 November 2026; Athena 115-job analysis and frozen snapshots.
- **3,026** = master unique job IDs; **115** = title-filtered candidate jobs; **112** = candidate jobs with at least one detected skill; **680** = unique job–skill links.
- **97.4%** is detection coverage, not extraction accuracy. The manual sample review is excerpt-based and provisional.
- **$0.16** is an approximate public-rate monthly scenario before free tier for Lambda, Step Functions, S3 storage and *one* Glue crawler run. It excludes other billed AWS components.


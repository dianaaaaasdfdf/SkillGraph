# SkillGraph — likely professor questions and grounded answers

**1. Why three data sources?** Arbeitnow provides live vacancy descriptions, ESCO standardizes selected skill concepts, and syllabus evidence makes the comparison institution-specific.

**2. Is ESCO a live API source?** No, we use an official versioned downloadable reference. The real repeated external API ingestion is Arbeitnow.

**3. How many API calls and how often?** A live run follows up to five Arbeitnow API pages; the schedule was configured for daily operation but is **disabled**. The documented runs were started manually.

**4. How do you avoid duplicates?** The ingestion master uses a stable prefixed source ID. A SHA-256 fingerprint detects changes; the curated link grain is one (`job_id`, `skill_name`) pair. Athena found zero duplicate links in the final cohort.

**5. What is new versus updated?** New means an unseen source identifier; updated means the identifier already exists but a hash of tracked fields differs; unchanged means the same hash.

**6. Why only 115 jobs from 3,026?** The first-stage filter selects data-role title keywords. It is a preliminary analytical sample, not all European data jobs. This limitation is recorded.

**7. Why not match every word in ESCO?** Short and ambiguous labels can yield false matches. We use 37 reviewed rules and keep vendor technologies as separate tags when no verified ESCO concept exists.

**8. What does 97.4% mean?** 112 of 115 candidate jobs had at least one detected skill; it says nothing about the precision or recall of each individual skill match.

**9. Was accuracy independently validated?** No formal precision or recall estimate. A provisional review of 30 evidence snippets identified one clear semantic false positive; the sample is not representative and full descriptions were not independently adjudicated.

**10. Does zero course evidence prove a curriculum gap?** No. It means our current reviewed syllabus evidence lacks a matching eligible phrase. We therefore call it 'needs curriculum review'.

**11. Why optimize 63 combinations?** With six binary workshop choices there are 2^6 = 64 possible sets, including the empty set; 63 are nonempty. The SQL evaluates feasible sets under each hour budget.

**12. Why did the recommended package change?** The observed candidate sample changed from 106 to 115; objective scores changed. It demonstrates sample sensitivity rather than a causal time trend.

**13. Is the 12-hour plan practical?** It is an illustrative introductory workshop scenario; we do not claim nine technologies can be mastered within 12 hours. Teaching feasibility would need expert evaluation.

**14. How is future operation supported?** The two Lambda functions run sequentially via Step Functions, raw batches and run reports are preserved, and Athena views can query refreshed JSONL. A daily schedule exists but is disabled; automation to fully refresh snapshots is still manual.

**15. What happens if a run fails?** Lambda exceptions can fail Step Functions; CloudWatch logs capture failures. The ingestion Lambda has a live S3 lock and replay dry-run mode. Returned business errors and whole-workflow overlap require more robust guards before unattended operation.

**16. Is the estimated cost the AWS bill?** No. Lambda measured GB-seconds, S3 footprint and one Glue crawler run support a hypothetical monthly estimate. It excludes other services and depends on pricing and free-tier eligibility.

**17. What is the main business value?** A repeatable, evidence-based starting point for deciding what to investigate in course design and what students might explore through optional workshops.

# Data dictionary

> **November 2026 project history.** This page describes the earlier version. For the final December implementation, see [the current documentation](../03_architecture.md).


The project maintains several dataset grains instead of trying to join every source directly in one table. The following field names reflect the Python code and observed Glue/Athena schema; when a crawler infers lowercase names, SQL uses the inferred form.

## Jobs — `sg_analytics`

| Field | Type / meaning | Origin |
|---|---|---|
| `job_id` | String: `arbeitnow:<slug or URL>` | Derived from API record |
| `title` | Original advertisement title | API |
| `company_name` | Company name | API |
| `location` | Location text, not country-normalized | API |
| `description` | Original HTML-rich description | API |
| `url` | Original job URL | API |
| `created_at` | Source timestamp cast to string | API |
| `first_seen` / `last_seen` | UTC timestamps in the master | Lambda |
| `candidate_flag` | Boolean indicating title-keyword match | Lambda |

**Grain:** One record per unique source job ID in the persistent master. Older IDs are retained even when no longer present in the current five-page API window. Hence `total stored jobs` should not be described as currently open vacancies.

## Job–skill matches — `sg_js_latest`

| Field | Meaning |
|---|---|
| `job_id` | Foreign key to job record |
| `skill_name` | Normalized display name from the 37-rule dictionary |
| `title`, `location` | Source context copied for review |
| `matched_text` | First matching string from cleaned job description |
| `evidence_snippet` | Nearby description text for human review |
| `esco_uri` | Unique ESCO URI, or NULL when not mapped |
| `mapping_status` | `ESCO_MAPPED` or `TECHNOLOGY_TAG` |
| `source_field` | `description` |
| `extraction_method` | `RULE_BASED_V1_1` |

**Grain:** At most one row per `(job_id, skill_name)` in the current Lambda output. A row indicates a detected text mention, not proven employment eligibility or required competency.

## Course evidence — `sg_skill_evidence` and `sg_cs_latest`

| Field | Meaning |
|---|---|
| `course_id` | Verified Corvinus course code |
| `course_name` | Course name |
| `skill_phrase` | Topic phrase extracted from supplied source |
| `evidence_source` | Source filename |
| `evidence_page` | Source page or blank if unavailable |
| `include_for_coverage` | Eligibility flag in original evidence table |
| `skill_name` | Normalized rule name in curated course–skill table |
| `course_evidence_type` | `DIRECT_TOPIC` or `RELATED_TOPIC` |
| `esco_uri` | Suitable reviewed ESCO concept when available |

**Grain:** The curated course table can contain multiple evidence links for the same course and skill; use `COUNT(DISTINCT course_id)` for documented-course coverage.

## ESCO — `sg_reference`

| Source JSONL field | Typical Athena field | Meaning |
|---|---|---|
| `conceptUri` | `concepturi` | Unique ESCO concept ID |
| `preferredLabel` | `preferredlabel` | Official English label |
| `altLabels` | `altlabels` | Alternative labels; not used as automatic mappings |
| `skillType` | `skilltype` | Classification metadata |
| `reuseLevel` | `reuselevel` | Classification metadata |
| `description` | `description` | Official description |

## Primary joins and aggregation safeguards

- Job master ↔ job skills: join on `job_id`.
- Course catalog ↔ course evidence: join on `course_id`.
- Curated job ↔ curated course skills: join on **reviewed `skill_name`** (current view) or URI for verified ESCO-mapped concepts. Prefer a future stable reviewed mapping ID for long-term use.
- Use `COUNT(DISTINCT job_id)` for demand rates, **not** number of text occurrences.
- Use `COUNT(DISTINCT course_id)` for course coverage, **not** evidence-row count.
- For optimization, deduplicate `(job_id, skill_name)` after merging topics from the selected modules.

## Quality report and snapshot

The extractor report contains `run_id`, `candidate_jobs`, `jobs_with_skills`, `jobs_without_skills`, `extraction_coverage_pct`, `job_skill_links`, `course_skill_evidence_links`, `skill_rules`, `job_counts_by_skill`, sample snippets and input S3 keys.

The Athena Parquet snapshot holds summary columns `skill_name`, `jobs_mentioning_skill`, `demand_pct`, `documented_courses`, `coverage_status`, `esco_uri`. Its 37 rows represent a **frozen analytical table**, not a fresh live extraction.

# 01 — Business problem, stakeholders and value

## 1. Background and motivation

Data-related roles cover a broad range of technical skills. A single advertisement may mention programming languages, cloud platforms, data pipelines, machine learning libraries and visualization tools. Meanwhile, a university programme describes its content through courses, topics and intended learning outcomes. These descriptions are not directly comparable: employers often use product names, while course documents may use general academic terminology.

The job market also changes more frequently than programme documentation. Students may see new tools mentioned in vacancies without knowing whether the underlying skills are already covered in their degree. Programme coordinators face the opposite problem: individual job advertisements are easy to find, but they do not provide an organized view of the topics worth reviewing across multiple roles.

The problem is therefore **not simply a lack of information**. It is the lack of a transparent and reproducible method for bringing together unstructured job descriptions and documented course content.

## 2. Business problem

Students and curriculum planners at Corvinus University of Budapest do not have an automated way to compare technical skills mentioned in a changing sample of data-related job advertisements with skills evidenced in the Data Science in Business BSc course materials.

A manual comparison would involve repeatedly searching job boards, reading descriptions, checking syllabi, and deciding whether different terms refer to the same skill. This takes time and can lead to inconsistent conclusions, particularly when a commercial product and a general technical concept are treated as equivalent.

SkillGraph is proposed as a small-scale **decision-support system** to make that comparison more structured. It does not attempt to evaluate individual students or certify the quality of the programme.

## 3. Main question and project objectives

**Main question:** *Which technical skills are frequently mentioned in our collected data-job advertisements, where can we find related evidence in the reviewed university course documents, and which additional short workshops could address the greatest observed demand under a limited time budget?*

The project addresses this through five objectives:

1. **Collect current data.** Use the public Arbeitnow API to obtain real advertisements and preserve raw records for future checks.
2. **Track changes.** Identify new, updated and unchanged advertisements using stable source identifiers and content fingerprints.
3. **Normalize the evidence.** Extract named skills from descriptions, attach suitable ESCO concept URIs where validated, and retain source evidence for university topics.
4. **Measure and compare.** Calculate transparent KPIs for observed skill demand, documented course coverage and possible review priorities.
5. **Support a decision.** Compare proposed introductory workshop combinations under explicit, hypothetical teaching-hour limits.

## 4. Stakeholders and expected value

| Stakeholder | Decision or problem | Value SkillGraph could provide |
|---|---|---|
| **Students** | Which skills should I explore in projects or independent study? | A current, source-backed list of technologies commonly mentioned in the sampled advertisements |
| **Programme coordinators** | Which technologies deserve closer syllabus review? | Prioritized evidence, without claiming that unmentioned technologies are definitely not taught |
| **Course instructors** | Is the curriculum mapping accurate for my course? | Traceable course-topic records that can be checked and corrected |
| **University career advisers** | Which practical skills could be discussed in workshops? | Examples of related technologies that appear together in the same advertisements |

These are **potential benefits**, not measured improvements in graduate employment outcomes. The project has not been tested as an intervention with students or teaching staff.

## 5. Data engineering challenges

The comparison requires more than counting keywords. SkillGraph deals with three sources that have different structures and frequencies:

- **Job advertisements:** unstructured description text, irregular location information and repeated API records.
- **ESCO:** a structured concept dictionary with stable identifiers, but some labels are ambiguous or do not correspond to branded technologies.
- **University course evidence:** limited syllabus and course materials that document topics rather than exact proficiency levels.

The processing therefore includes pagination, JSON ingestion, deduplication, change tracking, data flattening, rule-based text extraction, controlled ESCO mapping and many-to-many integration through Athena. A missing join is kept visible as an uncertainty rather than treated as definitive evidence of a missing skill.

## 6. Measures of success

For the university project, success means demonstrating a working end-to-end implementation and producing inspectable analytical outputs, rather than reaching a predetermined demand rate.

| Measure | Evidence collected on 29 November 2026 |
|---|---|
| Working live ingestion | 1,464 downloaded source records and 3,026 cumulative stored job IDs after the final successful run |
| Relevant analytical sample | 115 preliminary title-matched candidate advertisements |
| Skill extraction | 680 distinct job–skill links; 112/115 jobs with at least one detected skill (97.4% detection coverage) |
| Integration of three sources | Job skills, ESCO reference concepts and Corvinus course-topic evidence cataloged and joined in Athena |
| Data integrity | No orphan or duplicate job–skill pairs in the validated candidate dataset |
| Repeatable decisions | Five teaching-hour budgets, two objectives and 10 optimization scenarios preserved in Parquet |

The 97.4% figure is **detection coverage**, not extraction accuracy. Evaluating whether matches are genuinely relevant requires manual labelling of examples and remains a pending quality task.

## 7. Interpretation and project boundaries

The main analysis covers **115 preliminary data-related candidates** from the pages collected through one public API source. It is not a random or comprehensive sample of all European data vacancies. The source includes UK, Swiss and remote positions; unknown locations are not automatically treated as EU jobs. A title filter may exclude relevant roles or include unsuitable ones.

The curriculum data represents available verified programme and course documents rather than every lecture, assessment or teaching activity. A technology marked `NEEDS_CURRICULUM_REVIEW` has **no eligible matching course-topic evidence under the current method**. It does not mean Corvinus does not teach the topic.

Likewise, a technology mentioned in a job advertisement may appear as a preferred skill, an example, a current company tool or general context, rather than a strict hiring requirement. The proposed workshops are illustrative models: their hour values are assumed, and optimizing targeted mentions does not prove teaching effectiveness or improved employability.

## 8. Why this project is useful

SkillGraph demonstrates how cloud-based data engineering can turn frequently changing external information into a more structured source for educational decisions. Instead of manually comparing isolated advertisements and syllabi, a reviewer can inspect a dated dataset, examine extracted evidence, run SQL-based KPIs and test alternative workshop packages.

The main contribution is the **reproducible process and transparent interpretation**, not the claim that a small sample can determine what an entire university should teach. Next steps are to validate extracted mentions more systematically, improve source coverage and test the approach with programme stakeholders.

See [Data sources](02_data_sources.md), [Architecture](03_architecture.md), [KPI methodology](06_kpis_and_results.md) and [Limitations](11_limitations.md) for the detailed evidence.

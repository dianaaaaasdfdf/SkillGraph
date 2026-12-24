# 1. Business problem and stakeholder value

## Background

University programmes are usually reviewed on the academic calendar, while the technologies used by employers can change much faster. As a Data Science in Business student, I often see new tools in vacancy descriptions and have to check separately whether they are covered in my courses.

This is also a problem for universities. Job advertisements are spread across different websites, and course information is stored in separate documents or university platforms. Comparing these sources manually takes time, and the findings can become outdated before the next curriculum review.

The project focuses on the Data Science in Business programme at Corvinus University of Budapest. SkillGraph brings the available job-market and curriculum information together so that programme directors and career services can identify which skills are worth reviewing and decide where short workshops might be useful.

## Business questions

| Question | Existing problem | SkillGraph output |
|---|---|---|
| Which technologies appear most frequently in data-related jobs? | Individual searches provide only a small view of the market | Skill demand ranking and comparisons between two job sources |
| Which frequently mentioned skills are documented in the courses? | Syllabuses are stored separately and may require authentication | Skill matches and a list of areas requiring further review |
| How can limited teaching hours be used effectively? | Workshops may cover overlapping topics or repeat existing teaching | Comparison of six workshop options under different time limits |
| How relevant are the findings to students? | Many advertisements are for senior positions | Separate analysis of junior, internship and EU-oriented job groups |
| How can the university keep the information updated? | Manual analysis needs to be repeated regularly | Daily scheduled collection, processing and reporting |

## Stakeholders and their benefits

| Stakeholder | Role | Potential benefit |
|---|---|---|
| Programme director | Main decision-maker for programme development | Identify priority areas for curriculum review and allocate optional teaching hours |
| Course coordinators | Review course contents and learning outcomes | Check whether skills marked for review are already taught or should receive more attention |
| Career services | Support students in preparing for employment | Plan targeted workshops and focus on technologies mentioned in early-career vacancies |
| Students | Use the findings to guide their learning | Identify which tools are commonly used together and choose relevant training |
| Data engineer / university IT | Maintain the pipeline and manage access to data | Monitor scheduled runs, data quality, failures and operating costs |
| Employers | Indirect stakeholder supplying job-market information through postings | Potentially benefit from training that is better aligned with observed job requirements |

The goal is to support decisions, rather than automatically change a degree programme. Final decisions about teaching should be made by course coordinators and the programme director.

## Main project requirements

To answer these business questions, I designed the pipeline to:

- Collect two live job feeds on a daily schedule and analyse them separately.
- Select data-related roles using English job title keywords.
- Identify skills using 37 defined skill rules and map relevant concepts to ESCO.
- Match job skills with the selected curriculum evidence using Athena SQL.
- Keep course-document references and approval status separate from unverified skill mentions.
- Calculate comparable KPIs and evaluate workshops under different teaching-hour budgets.
- Preserve the input versions, output reports and history of successful and failed executions.

The design could later be adapted to other university programmes by registering their courses and defining the relevant job roles and skills.

## How I evaluate the project

From a technical perspective, the pipeline should retrieve valid data, avoid duplicate records, produce consistent SQL results and execute automatically without manual intervention. Its outputs should remain available even if a later run fails.

From a business perspective, the output should help stakeholders understand which skills to review and which workshop combinations might be worth considering.

SkillGraph does not measure employment rates, salary changes, individual student skills, learning improvement or the financial return on teaching. These would require different datasets and further evaluation.

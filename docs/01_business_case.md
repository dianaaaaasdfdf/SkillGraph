# 1. Business case

## Why I chose this topic

As a Data Science in Business student, I frequently see tools in job advertisements and want to know whether our courses cover them. Checking job boards and course documents manually takes time, and the job market changes faster than the curriculum review cycle.

I built SkillGraph to bring this information together. The project compares skills mentioned in real job ads with the available curriculum evidence. It shows which skills are in demand, which are documented in courses and which should be reviewed.

## Who would use it?

| Stakeholder | How it helps |
|---|---|
| Programme director | Decide which subjects or skills should be reviewed and how to allocate limited teaching hours. |
| Course coordinators | Check whether a skill is already taught and confirm new curriculum evidence. |
| Career services | Organise workshops that address frequently mentioned skills, including those relevant to entry-level jobs. |
| Students | Understand employer demand and choose training that complements their courses. |
| University IT | Maintain data collection, monitor quality and control costs. |

## What questions can the project answer?

1. Which skills appear most frequently in the selected job advertisements?
2. Which of those skills have a documented match in university courses?
3. Which technologies are commonly mentioned together?
4. Which combination of workshops addresses the most distinct advertisements within a teaching-hour budget?
5. Do the findings change when I focus on early-career advertisements or EU jobs?

I use two job feeds, course documents and ESCO to answer these questions. The pipeline has a daily schedule, stores each run separately, checks its SQL results against Python and produces a dashboard.

## What success means

Technically, I want valid data, consistent calculations and repeatable executions. From a business perspective, I want results that help a programme director or career services decide what to review. The system does not measure employment, salaries or actual learning improvement.

I would eventually like to use the same architecture for other university majors, with separate job searches, skill catalogues and course evidence.

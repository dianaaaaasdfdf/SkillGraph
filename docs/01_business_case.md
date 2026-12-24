# 1. Business problem and stakeholder value

## Context

University programmes are revised on academic cycles, while technologies used in job advertisements change faster. Reviewing curricula through static syllabuses and occasional manual searches makes it difficult to identify emerging demand, audit whether a course provides evidence of the requested skills, and decide which gaps deserve scarce workshop hours. Individual students can search vacancies, but their observations do not produce a repeatable, comparable programme-level signal.

SkillGraph is a prototype for Corvinus University of Budapest's Data Science in Business programme. The use case is labour-market alignment: connect current skill evidence in job postings to existing course evidence, quantify coverage and prioritise review. The target decision is not to change an accredited curriculum automatically. Instead, the output supports a programme director and career services in selecting a small teaching intervention and asking course coordinators targeted questions.

## Problem decomposition

| Decision question | Current pain | SkillGraph output |
|---|---|---|
| What technologies recur in data roles? | Searching individual ads is time-consuming and noisy | Source-specific demand rankings and co-occurrence |
| Are frequently mentioned skills documented in selected courses? | Syllabuses are dispersed and may require login | Canonical skill links, curriculum evidence flag, ranked review candidates |
| Which interventions fit the available teaching time? | Choosing the loudest technology can duplicate existing teaching or cover the same ads | Constrained optimization over six workshop options and two objectives |
| Are recommendations relevant to students? | Senior positions may dominate job boards | Explicit early-career and EU-oriented cohorts, with sample-size warnings |
| Can the analysis run repeatedly? | One-time spreadsheets become outdated | Daily AWS scheduler, isolated snapshots, actual scheduled-run evidence |

## Stakeholders

| Stakeholder | Role / responsibility | Proposed value / action |
|---|---|---|
| Programme director (primary decision-maker) | Allocate optional teaching hours; approve review | Review high-demand technologies lacking documented evidence and approve a limited workshop portfolio |
| Course coordinators (data owner and reviewer) | Confirm syllabus evidence and outcomes; maintain curriculum | Resolve flagged mentions, reject prerequisites or staff-biography references, approve versioned evidence |
| Career services | Translate job-market signals into student support | Target early-career and EU-relevant skills, choose training and employer events |
| Students | Build portfolios and choose workshops | Understand observed technology combinations; discuss skills without mistaking ad mentions for hiring guarantees |
| Data engineer / university IT | Operate, secure and monitor the pipeline | Investigate failure alarms, source drift, quality gates, cost and freshness |
| External employers (indirect) | Provide signals through published ads | Potentially stronger alignment of learning opportunities with observed recruiting language |

## Scope and requirements

- Focus on data-related roles with English title cues and 37 canonical skill rules.
- Collect two bounded live job feeds on a daily cadence; keep samples and methods separate.
- Reconcile two sets of detected ad-skill pairs with the same pinned curriculum evidence using SQL.
- Keep course-document evidence traceable, private where required, and distinct from verified course coverage.
- Return repeatable, interpretable metrics with explicit denominators, and compare possible interventions with different budgets.
- Preserve historical execution evidence, failed runs, input hashes and outputs.
- Support future programme extension through course IDs, authorised documents and a broader role/skill dictionary, not through assumed access to private Moodle content.

## Success criteria

Technical: successful automatic execution, valid non-empty source data, deterministic matching, SQL agreement, separate source status, repeatable output and retained prior successful runs. Business: stakeholders receive an actionable, evidence-qualified ranking and feasible workshop plan. The project does not measure employment outcomes, salaries, student skills, learning improvement or return on teaching investment; those would require additional data and evaluation.

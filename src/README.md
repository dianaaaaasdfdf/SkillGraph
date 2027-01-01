# Python files

I used Python to collect the data, match skills, calculate the results and generate the dashboard.

| File | What it does |
|---|---|
| [pilot.py](pilot.py) | Sets up and updates AWS resources, starts tests and downloads results. Runs in CloudShell. |
| [pipeline.py](pipeline.py) | Main Lambda code. Collects Arbeitnow data, runs the other modules, writes to S3 and checks Athena results. |
| [engine.py](engine.py) | Cleans text and matches job and course skills using matching rules and ESCO. |
| [sources.py](sources.py) | Checks public course pages, reads private syllabus files and manages new course registrations and approvals. |
| [eurojobs.py](eurojobs.py) | Collects EuroJobs advertisements and maps their skill tags. |
| [analytics.py](analytics.py) | Calculates skill demand, curriculum coverage and skill combinations. |
| [segments.py](segments.py) | Groups Arbeitnow ads by role, seniority and location. |
| [decision.py](decision.py) | Finds the best workshop combination within the teaching-hour limit. |
| [reporting.py](reporting.py) | Creates the HTML dashboard. |

The eight processing modules run in Lambda. I used AI to help write `pilot.py` instead of setting up every AWS resource manually, and relied on AI to draft and maintain much of `sources.py`.

Other files:

- `source_registry.json` and `public_urls.json`: course information and optional public links.
- `pypdf/`: an external Python library for reading PDFs, not code I wrote.
- [CODE_SHA256.txt](CODE_SHA256.txt): fingerprints of the [24 December deployed source](https://github.com/dianaaaaasdfdf/SkillGraph/tree/29b85ba4198399191521fce297c47d37357d44aa/src). These identify that historical version, not the current files.

See [how to run the project](../docs/04_implementation.md), [tests](../tests/README.md) and [AI assistance](../docs/11_references.md#ai-assistance).

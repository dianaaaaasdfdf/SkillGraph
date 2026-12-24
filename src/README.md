# Python source code

The December pipeline starts in `pipeline.handler`. I used `pilot.py` from CloudShell to deploy and upgrade the function, create test schedules and check execution results.

| File | What it does |
|---|---|
| [pilot.py](pilot.py) | Deployment, scheduling, controlled failure tests, monitoring and report downloads |
| [pipeline.py](pipeline.py) | Processes each run, collects Arbeitnow data, writes S3 facts, runs Athena and saves results |
| [engine.py](engine.py) | Cleans text, identifies skills and matches course evidence using the ESCO vocabulary |
| [sources.py](sources.py) | Checks public course pages and processes available registered course documents |
| [syllabus.py](syllabus.py) | Screens proposed private text evidence |
| [eurojobs.py](eurojobs.py) | Retrieves EuroJobs advertisements, maps provider tags and produces source comparisons |
| [analytics.py](analytics.py) | Calculates skill demand, coverage, combinations and changes between snapshots |
| [segments.py](segments.py) | Groups primary source advertisements by role, seniority and location cues |
| [decision.py](decision.py) | Evaluates workshop combinations and teaching-hour limits |
| [reporting.py](reporting.py) | Produces the HTML dashboard from the run report |
| [source_registry.json](source_registry.json), [public_urls.json](public_urls.json) | Registered course sources and public URL overrides |
| [CODE_SHA256.txt](CODE_SHA256.txt) | Checksums of the Python files deployed for the recorded AWS run |
| `pypdf/` | Third-party PDF parsing dependency, with its original license |

To follow the current implementation steps, see [Implementation and reproduction](../docs/04_implementation.md). For offline checks, see [Tests](../tests/README.md).

The current Python files have been reformatted consistently without changing the parsed Python structure. The deployment checksums refer to the [exact source used for the recorded AWS run](https://github.com/dianaaaaasdfdf/SkillGraph/tree/29b85ba4198399191521fce297c47d37357d44aa/src), rather than the reformatted files. See the implementation documentation for the distinction.

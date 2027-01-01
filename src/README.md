# Python source code

The December pipeline starts in `pipeline.handler`. I used `pilot.py` from CloudShell to deploy and upgrade the function, create test schedules and check execution results.

| File | What it does |
|---|---|
| [pilot.py](pilot.py) | Deployment, scheduling, controlled failure tests, monitoring and report downloads |
| [pipeline.py](pipeline.py) | Processes each run, collects Arbeitnow data, writes S3 facts, runs Athena and saves results |
| [engine.py](engine.py) | Cleans text, identifies skills and matches course evidence using the ESCO vocabulary |
| [sources.py](sources.py) | Checks public course pages, discovers dynamic S3 registrations, validates documents and incorporates hash-bound approvals |
| [eurojobs.py](eurojobs.py) | Retrieves EuroJobs advertisements, maps provider tags and produces source comparisons |
| [analytics.py](analytics.py) | Calculates skill demand, coverage, combinations and changes between snapshots |
| [segments.py](segments.py) | Groups primary source advertisements by role, seniority and location cues |
| [decision.py](decision.py) | Evaluates workshop combinations and teaching-hour limits |
| [reporting.py](reporting.py) | Produces the HTML dashboard from the run report |
| [source_registry.json](source_registry.json), [public_urls.json](public_urls.json) | Packaged course sources and public URL overrides; new private courses can be registered in S3 |
| [CODE_SHA256.txt](CODE_SHA256.txt) | Checksums of the Python files deployed for the recorded AWS run |
| `pypdf/` | Third-party PDF parsing dependency, with its original license |

To follow the current implementation steps, see [Implementation and reproduction](../docs/04_implementation.md). For offline checks, see [Tests](../tests/README.md).

For the December 24 snapshot, Python files were reformatted without changing their parsed structure. On December 29, `sources.py` was intentionally updated and the new behaviour was validated in live AWS. See [dynamic curriculum registration](../docs/09_dynamic_curriculum.md). The deployment checksums refer to the [exact source used for the recorded AWS run](https://github.com/dianaaaaasdfdf/SkillGraph/tree/29b85ba4198399191521fce297c47d37357d44aa/src), rather than the reformatted files. See the implementation documentation for the distinction.

On 1 January 2027, the optional plain-text inbox screening module was removed from the current source and deployed Lambda. Registered PDF, DOCX and Markdown course processing and hash-bound approvals remain in `sources.py`. The December 24 checksum manifest remains historical.

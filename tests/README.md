# Repository validation

Run `python tests/validate_repo.py` from the repository root. This checks: (1) frozen 115-job KPIs and 10 optimization scenarios, (2) course/ESCO reference row counts, (3) JSON syntax, (4) Python source compilation and (5) local Markdown links.

The same test is configured as a lightweight GitHub Actions check on `push` and `pull_request`. **This is an offline consistency check**, not an AWS integration test and not a substitute for the dated Lambda/Step Functions evidence. No AWS credentials are required or stored by the action.

# Repository validation

From the repository root, run:

    python tests/validate_repo.py

This script checks (1) the saved 115-job demand table and 10 optimization scenarios, (2) course/ESCO reference row counts, (3) JSON syntax, (4) Python source compilation and (5) local Markdown links.

It uses the Python standard library, requires no AWS credentials and can be run locally. **This is an offline consistency check**, not an AWS integration test and not a substitute for dated Lambda, Step Functions or Athena evidence. No GitHub Actions workflow is included in this repository version.

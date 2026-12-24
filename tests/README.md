# Software tests and result validation

I used offline tests to check the pipeline functions and verify the exported analytical results independently of AWS.

From the repository root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python tests/validate_evidence.py
```

The first command runs the 15 unit tests for data cleaning, skill matching, workshop options, source handling, approvals and reporting. They use small fictional test inputs. The second command checks the actual exported data, including the input and dashboard hashes, aggregate counts, percentages and scenario constraints.

The same current-version commands are configured in [GitHub Actions](../.github/workflows/checks.yml), so the repository can be checked automatically. These tests are separate from the live AWS workflow executions described in [automation and monitoring](../docs/08_operations.md).

The earlier `validate_repo.py` file is retained as part of the November project history. It checks the original 115-advertisement analysis rather than the December results.

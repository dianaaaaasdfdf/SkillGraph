# Tests

I use tests to check that the code works and that the exported results are consistent.

Run from the repository root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python tests/validate_evidence.py
```

- **22 unit tests:** check cleaning, skill matching, workshop selection, course registration, approvals and reporting using small example inputs.
- **Result validation:** checks the saved counts, percentages, workshop limits and file fingerprints against the recorded evidence.
- **GitHub Actions:** [runs these checks automatically](../.github/workflows/checks.yml). A passing check means the repository tests passed, not that AWS ran successfully.

See [live AWS tests](../docs/08_operations.md) for the actual workflow executions.

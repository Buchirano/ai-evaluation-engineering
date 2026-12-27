# Contributing

This repository is Boltz Automation's public proof of work. Contributions
follow the same rules the code teaches:

- **Standards before outputs.** Any new benchmark task ships with its
  grading standard (hidden tests or rubric) written before candidate
  results are examined.
- **Every claim gets checked.** Numbers in reports and READMEs must be
  reproducible from the code and data in the repo. If a number cannot be
  re-derived, it does not ship.
- **Original material only.** No client work, no platform task content,
  no third-party data. Tasks are written for this repository.
- **Tests for the tests.** New hidden tests must fail on the shipped
  (broken) code and pass on the reference solution, and the mutation
  check must still catch every flawed variant.

Run before submitting:

```bash
pip install -e .
pytest
python examples/run_demo.py
python examples/run_mutation_check.py
python projects/repo-benchmark-pack/run_pack.py
```

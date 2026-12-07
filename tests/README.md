# tests

`test_core.py` has 6 tests: tree depth counting, the corruption (only correct points flip, in the right number), the objective and the Theorem 4.3 bound, the dataset hash check, and the runner's refusals to run without a seal or to overwrite results.

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

Run it from the package folder. Expected: `6 passed`. The tests import `scripts/runner.py`, which needs the `prt` toolkit at `../../toolkit`. The file is sealed in results/freeze.json.

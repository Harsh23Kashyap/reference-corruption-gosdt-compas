# Environment

Python 3.12 with gosdt 1.0.4 from PyPI (prebuilt wheel, no compiler needed) and the pins in uv.lock.

On a fresh machine with uv installed:

```
cd environment
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
.venv/bin/python -m pytest -q ../tests
```

`--frozen` installs exactly what uv.lock lists. Do not relock to a newer scikit-learn without testing: with 1.9.1, check_array rejects the force_all_finite argument that the gosdt 1.0.4 wrapper passes, and predict fails. Versions between 1.5.2 and 1.9.1 were not tried.

The data is the COMPAS file bundled with https://github.com/ubc-systopia/gosdt-guesses at commit b9116d0557613dc42ff1fcefcf0bc0be91db1620, expected at ../../cache/repos/gosdt-guesses/datasets/compas.csv relative to the package (a shallow clone of that commit). src/core.py checks its sha256 before use.

Runs take no credentials and no network after the install.

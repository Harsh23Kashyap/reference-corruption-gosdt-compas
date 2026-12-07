# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop, macOS (Darwin 25.6.0), CPU only.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Lockfile: environment/uv.lock (17 packages), sha256 bd437fcc204f48ab31649a25a2a7680ccc2aa12d9e510b3f0b2e5e929b4a6c23; project file environment/pyproject.toml, sha256 42faa182c0e0235f3f161009563e049899b7f9f440ec5574ae32cbaedcb67335.
- Direct pins: gosdt 1.0.4 (prebuilt macOS arm64 wheel, BSD 3-Clause), scikit-learn 1.5.2, numpy 2.1.3, pandas 2.2.3, pytest 8.3.4. scipy 1.18.1 comes in through scikit-learn.

## Install commands used

```
cd environment
uv lock --python 3.12
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
```

The first lock resolved scikit-learn 1.9.1, numpy 2.5.5 and pandas 3.1.2. With those, GOSDTClassifier.predict failed because the wrapper passes force_all_finite to check_array, which scikit-learn 1.9.1 rejects. Pinning scikit-learn 1.5.2 fixed it.

## Pinned inputs

- COMPAS: cache/repos/gosdt-guesses/datasets/compas.csv at commit b9116d0557613dc42ff1fcefcf0bc0be91db1620, 6907 rows plus a header, sha256 ad622044b3aedb8bcd238d6e1c702b11a69c743b843d80e1373f3064a173e04a. src/core.py refuses to load a file with any other hash. The upstream has no license, so raw rows stay out of public files.
- Paper: arXiv 2112.00798v7, sha256 605787948e9c612b9126c25bddc322e6d0c34d76b6cd09f8aa62cdb2bed02c42.

## Preflight

- import gosdt, scikit-learn, numpy, pandas: pass.
- tests/test_core.py: 6 passed in 3.71 s (tree shape, nested corruption, objective and bound arithmetic, dataset hash check, runner refuses without a seal, runner refuses to overwrite).
- Development fold: 4 fits in 76.9 s wall (results/dev/receipt-s0-f0.json.gz).
- Projected evaluation cost: 5 folds of 9 fits. From the development fold, a fit without the lower-bound guess took 21.1 s, one at dose 0 took 13.8 s, and the two collapsed doses took under 0.1 s. Assuming the low doses behave like dose 0, about 100 s a fold and 8 to 10 minutes in total. This is an estimate, not a measurement.
- Working data: the environment is the only large item (environment/.venv, not sealed, rebuilt from the lockfile).

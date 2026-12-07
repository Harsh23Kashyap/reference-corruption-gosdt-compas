# Reference corruption and lower-bound guessing in GOSDT

An independent study of "Fast Sparse Decision Tree Optimization via Reference Ensembles" by McTavish, Zhong, Achermann, Karimalis, Chen, Rudin and Seltzer (AAAI 2022, arXiv 2112.00798v7). It reproduces one COMPAS result from the paper, then corrupts the reference model's labels on purpose and measures what lower-bound guessing does.

## Question

On COMPAS, how much reference error can lower-bound guessing in GOSDT absorb before the tree it returns gets worse, and does a root-level rule predict where that starts?

The rule compares the corrupted reference's root bound, e(p) + λ, with R_th, the objective of the tree found on the same fold with no lower-bound guess. ΔR is the guessed tree's objective minus R_th. A tie is |ΔR| ≤ 0.001, one leaf's penalty.

## Finding

Outcome A by the protocol's rule: the root comparison held.

- Below the crossing (e(p) + λ under R_th), the guessed tree tied the control in 15 of 15 cells (rate 1.00, Clopper-Pearson 95 percent interval 0.78 to 1.00).
- Above the crossing (e(p) + λ more than 0.005 over R_th), it lost objective in 21 of 23 cells (rate 0.913, interval 0.72 to 0.99).
- 2 of the 40 cells fell inside the 0.005 band and are left out of both rates.
- Both misses are at dose 0.02, the lowest dose on the above side.

The control is GOSDT with the same thresholds and no lower-bound guess, fit once per fold. All 5 control fits converged, with mean training accuracy 0.6897 and mean test accuracy 0.6745.

## What was reproduced, extended and built

- Reproduced: the paper's GOSDT+th+lb arm on COMPAS (λ = 0.001, depth limit 5, reference from gradient boosting with 20 trees of depth 3). At dose 0 the guessed tree tied the control in 5 of 5 folds. Mean training accuracy was 0.6890 and mean test accuracy 0.6745, against 0.688 and 0.681 in Table 6 of the paper. The code is gosdt 1.0.4 from PyPI, not the 2022 code the paper ran.
- Extended and measured: 5 folds of one 5-fold split (split seed 1, 6907 rows), each fit at 8 doses of reference corruption (0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1 and 0.3), for 40 cells. Dose p flips that share of the reference labels that were correct. The Theorem 4.3 bound held in 40 of 40 cells. PROTOCOL.md fixed the rule, the doses and the outcomes before the run, and results/freeze.json seals it.
- Built: a static site with the crossing chart and a run ledger application. You choose a fold and a dose, compare the guessed tree with the control, play the run back and export the case as JSON. `website/tools/check_export.py` checks an export against the saved results.

## How to run

Install the environment (Python 3.12, uv):

```
cd environment
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen --python 3.12
```

Data: `src/core.py` reads COMPAS from `../../cache/repos/gosdt-guesses/datasets/compas.csv`, relative to this folder, and stops unless its sha256 is ad622044b3aedb8bcd238d6e1c702b11a69c743b843d80e1373f3064a173e04a. That file comes from https://github.com/ubc-systopia/gosdt-guesses at commit b9116d0557613dc42ff1fcefcf0bc0be91db1620 and is not included here.

```
mkdir -p ../../cache/repos
git clone https://github.com/ubc-systopia/gosdt-guesses ../../cache/repos/gosdt-guesses
git -C ../../cache/repos/gosdt-guesses checkout b9116d0557613dc42ff1fcefcf0bc0be91db1620
```

Tests (6): `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`

Validators on the saved outputs, Python standard library only:

```
python3 -B validate/validate_extension.py --out "$(mktemp -d)/extension-validation.json"
python3 -B validate/compare_rerun.py --out "$(mktemp -d)/rerun.json"
```

The first prints `"passed": true, "checks": 31` with 12 of 12 planted corruptions rejected. The second prints `"matched": true, "differences": 0`.

Runs and the rerun: `scripts/runner.py evaluate` fits the sealed cohort into results/evaluation, and `scripts/rerun_clean.py` repeats it into results/rerun. Both refuse to overwrite an existing output folder. Both, and the tests, import receipt helpers from a separate toolkit (`prt`) expected at `../../toolkit`, which this repository does not include. The evaluation took 575 s of fold time on one laptop.

Site (Node and npm):

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path for the build (default `./`). `npm run build` first runs `build/project_data.py`, which writes `public/data.json` from the validated results only. `npm run check` prints `projection check: 40 cells, 5 controls, 22 claims, 22 claim sentences on the page: PASS`. `npm run preview` serves `dist/` on 127.0.0.1.

## Evidence labels

CLAIMS.md and claims.json list 22 claims, each with its label and evidence files.

- clean rerun (16 claims): the first run was repeated in the same locked environment with bytecode and caches off, and matched it exactly in 45 of 45 rows.
- locally frozen (4): fixed by the sealed protocol and lockfile.
- separately implemented local validation (1): the validator in validate/, which imports nothing from the study code, passed 31 of 31 checks.
- unrun (1): work that has no command yet.

No claim is labelled fresh reproduced, because the environment was not rebuilt for the rerun.

## Limits

- One dataset (COMPAS as bundled at commit b9116d0, 6907 rows), one λ (0.001), one depth limit (5) and one reference model.
- The corruption is synthetic: random flips of reference labels that were correct.
- The 5 folds share one split, and the 8 cells of a fold share one control fit. The intervals treat cells as independent, so they understate the uncertainty. The gap-rate interval still reaches down to 0.72.
- This study chose the tie margin (0.001) and the band width (0.005). A tie is judged on the objective, so 6 of 15 tied cells below the crossing hold a tree that differs from the control.
- 3 of 40 dosed fits ended with status NON_CONVERGENCE; all 3 are below cells that tie, and the rerun gave the same statuses.
- The paper's fold seed is not stated on the pages read, so no fold matches a printed fold. Dose-0 mean test accuracy is 0.0065 under Table 6.

FINDINGS.md has the full list, the failures and the unrun work.

## Licenses and credits

- Code and text written for this study: MIT, see LICENSE.
- gosdt 1.0.4: BSD 3-Clause, installed from PyPI by the lockfile; no gosdt files are copied here.
- COMPAS and the paper are not included. DATA_AND_LICENSES.md gives their terms.
- Site build tools (Vite, MIT; TypeScript, Apache-2.0) and the Unslop design guidance (CC BY 4.0): THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of "Fast Sparse Decision Tree Optimization via Reference Ensembles"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.

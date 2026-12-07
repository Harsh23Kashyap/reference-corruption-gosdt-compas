# Protocol: how much reference error does lower-bound guessing absorb on COMPAS?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal` (results/freeze.json). Only the development slice (split seed 0, fold 0) has been run; see results/exposure-ledger.md. The evaluation cohort below has not been loaded, split or fit.

## Question

In GOSDT with threshold and lower-bound guessing (McTavish et al., AAAI 2022, Section 4.3), with the thresholds held fixed, how does the training objective of the guessed tree change as the reference labels used for the lower-bound guess get worse, and does a root-level rule predict the reference error at which the tree starts to change?

## Hypothesis

The guessed lower bound of a subproblem is (points in it the reference misclassifies) / N + λ, and a subproblem counts as solved once a subtree reaches an objective at or below it. Let R_th be the objective of the tree found on the same fold with no lower-bound guess, e(p) the training error of the reference after corruption at dose p, and ΔR(p) the guessed tree's objective minus R_th.

- Cells below the crossing (e(p) + λ < R_th): ΔR(p) is within the tie margin, |ΔR| ≤ 0.001.
- Cells above the crossing (e(p) + λ > R_th + 0.005): ΔR(p) > 0.001.
- Cells in the band between are reported and left out of the primary count.

Outcomes: A (root rule holds) if at least 90 percent of below cells tie and at least 90 percent of above cells show a gap; B (early gaps) if more than 10 percent of below cells show a gap; C (late or absent gaps) if more than 10 percent of above cells tie. B and C are judged separately and can both occur.

## Data

COMPAS as bundled with github.com/ubc-systopia/gosdt-guesses at commit b9116d0 (datasets/compas.csv, 6907 rows, 7 features, label two_year_recid), sha256 ad622044b3aedb8bcd238d6e1c702b11a69c743b843d80e1373f3064a173e04a, checked by src/core.py before every load. No upstream license; raw rows never leave the cache.

## Evaluation cohort

- Rule fixed now: scikit-learn KFold, 5 splits, shuffle on, split seed 1; all 5 folds (5525 or 5526 training rows, 1381 or 1382 test rows each). Each fold is fit at 8 doses: 0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.3, so 40 fold-dose cells.
- Development slice used before the seal: split seed 0, fold 0, at doses 0, 0.1 and 0.3 (results/dev). It is not part of the cohort and is not pooled with it.
- Cohort size: 5 folds is the smallest that clears the precision floor in the Analysis plan (one full split, and at least 8 cells on each side of the crossing).

## Methods

Per fold, in scripts/fit_fold.py through src/core.py:

1. Threshold guessing: gosdt ThresholdGuessBinarizer, 20 trees of depth 3, learning rate 0.1, random_state 0, column elimination on, fit on the training fold; the test fold is transformed with the same thresholds.
2. Reference labels: scikit-learn GradientBoostingClassifier with the same settings, fit on the binarized training fold, predictions on the training fold.
3. Corruption at dose p: among training points where the reference label equals the true label, flip the reference label on the first round(p × count) points of one permutation drawn with seed 1000 × split seed + fold. A larger dose flips a superset of the points a smaller dose flips.
4. Fits: GOSDTClassifier, λ = 0.001, depth_budget 5 (depth limit 5; root-only counts as depth 0), worker_limit 1, time_limit 600 s. One fit without y_ref (the control) and one fit with each corrupted y_ref.
5. Recorded per fit: status, solver and wall seconds, training errors, training and test accuracy, leaves, realised depth, objective = errors / N + λ × leaves.
6. Mechanism check (one per cell): the Theorem 4.3 bound with the control tree as the comparison tree, (reference errors) / N + (control-tree errors on points the corrupted reference gets right) / N + λ × (control leaves). The guessed tree's objective must not exceed it.

Run under the heavy lock: `cd toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/runner.py evaluate`. The runner checks the seal, refuses to overwrite results/evaluation, and keeps one gzip receipt per fold.

## Control

GOSDT with threshold guessing and no lower-bound guess on the same binarized fold, with the same λ, depth limit and time limit. It sees the same features and labels as every dosed arm and, when it converges, is the exact optimum of objective (3) on those features under the depth limit, so it is the strongest equally informed comparator. Dose 0 doubles as the paper's own GOSDT+th+lb arm.

## Primary endpoint

The two cell rates: the tie rate among below cells and the gap rate among above cells, both with counts. Numerical target for outcome A: both at least 0.90. Paper-ordering check on the same cohort: at dose 0, the tree ties the control in at least 4 of 5 folds.

## Analysis plan

- Independent unit: the fold. Cells are clustered within folds (8 doses share one control fit and one permutation), and the 5 folds share training rows, so no test treats cells as independent draws. Results are reported per fold and as counts.
- Classification of each cell uses that fold's own R_th and e(p); the 0.005 band above the crossing is excluded from both rates.
- Minimum detectable effect, from the development fold (R_th 0.3212, e(0) 0.3108, crossing at p = 0.0137, band end at p = 0.021): each fold is expected to give 3 below cells (doses 0, 0.005, 0.01), 1 band cell (0.02) and 4 above cells (0.03 to 0.3), so about 15 below and 20 above cells. With 15 below cells, outcome B needs at least 2 gaps; the chance of seeing that is 0.83 if the true early-gap rate is 0.2 and 0.97 if it is 0.3, and 0.17 if it is 0.05. With 20 above cells, outcome C needs at least 3 ties; the chance is 0.91 if the true tie rate is 0.25.
- Precision floor: at least 8 below cells and 8 above cells; otherwise the primary is inconclusive.
- Discordant-pair floor: the dose-0 comparison is paired by fold; the paper ordering counts as reproduced only with at least 4 of 5 folds tied, and a sign test on 5 discordant folds can reach one-sided p = 0.031 at best.
- Equivalence margin for a tie: |ΔR| ≤ 0.001, one leaf's penalty or about 5.5 training errors at N = 5525.
- Method: counts, rates and exact (Clopper-Pearson) 95 percent intervals for the two rates; no pooling with the development fold.
- Seeds: split seed 1; GBDT random_state 0; corruption seeds 1000 to 1004.
- Inconclusive: a control fit that times out or fails drops its fold (its cells have no R_th); if that leaves fewer than 8 cells on either side, the primary is inconclusive.

## Secondary measures

- Test accuracy, leaves and depth of every fit.
- Share of the allowed slack used, ΔR / (bound minus R_th), per above cell.
- Solver seconds per fit, descriptive only (one laptop, not a timing study).
- Dose-0 training and test accuracy against the Table 6 level (0.688 and 0.681).

## Costs

The development fold took 76.9 s wall for 4 fits. Estimated cohort cost: about 100 s a fold, 8 to 10 minutes for 5 folds, one CPU thread, no network, under 50 MB of outputs. The estimate assumes low-dose fits take about as long as dose 0 did (13.8 s).

## Rerun tolerance

The solver runs single-threaded and every seed is fixed, so a clean rerun must reproduce training errors, leaves, depth and the cell classification exactly in all 40 cells. Solver seconds may differ and are not compared.

## Failure handling

- A crash or timeout keeps its receipt and progress line; the fix goes in AMENDMENT-1.md and a new run directory, and the first directory is never deleted or overwritten.
- A Theorem 4.3 violation in any cell is reported as an implementation discrepancy with the cell's numbers, never dropped.
- A control timeout drops that fold from the primary and is reported.
- No rerun is made to change a result.

## Validation scope

A separate validator, written by a different agent and importing nothing from src/ or scripts/, recomputes from results/evaluation/arms.jsonl and the receipts: each objective from training errors, N, leaves and λ; ΔR; the crossing class of each cell; the two rates and intervals; and agreement of bound_holds with the recorded numbers. Re-deriving the Theorem 4.3 bound from raw labels is out of scope, because per-row predictions are not stored.

## Unrun

- The evaluation cohort: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/runner.py evaluate`
- The validator and the clean rerun.
- Natural weak references (candidate 2 in IDEAS.md) and the Corollary 4.3.1 audit (candidate 3).
- GOSDT without any guessing (1800 s per fit in the paper), depth limits other than 5, and the Figure 7 tree spot check, which needs the paper's unstated fold seed.

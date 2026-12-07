# Baseline fidelity

Written 2026-12-02 before the baseline ran. The Verdict section was added after the run.

## Reported

Table 6 (page 23 of arXiv 2112.00798v7), COMPAS, GOSDT with threshold guessing, λ = 0.001, depth limit 5, reference GBDT of 20 trees of depth 3, learning rate 0.1, five-fold cross validation:

- GOSDT+th+lb: training time 25.94 ± 9.083 s, training accuracy 0.688 ± 0.003, test accuracy 0.681 ± 0.013.
- GOSDT+th (no lower-bound guessing): training time 34.807 ± 15.298 s, training accuracy 0.688 ± 0.003, test accuracy 0.68 ± 0.014.
- The caption does not define the ± spread. Figure 7b (page 8) shows the fold-2 tree for GOSDT+th+lb at depth limit 5: training accuracy 0.685, test accuracy 0.696, 9 leaves.

The ordering this baseline must show: adding lower-bound guessing leaves training accuracy unchanged at three decimals, and both arms reach about 0.688 training accuracy.

No released outputs, logs or checkpoints were found for this table: the experiment harness (github.com/ubc-systopia/tree-benchmark) was not opened at quick depth. So this baseline is a small fresh run on a development slice, not a replay.

## Ours

- Code: PyPI gosdt 1.0.4 (2025 release) instead of the 2022 code the paper ran.
- Libraries: scikit-learn 1.9.1, numpy 2.5.5, pandas 3.1.2, Python 3.12.13 (environment/uv.lock).
- Hardware: Apple laptop, one solver thread (worker_limit 1). The paper used one thread of a 2.1 GHz Xeon E5-2683 v4.
- Data: datasets/compas.csv from the code repository at commit b9116d0 (6907 rows, 7 features), sha256 ad622044b3aedb8bcd238d6e1c702b11a69c743b843d80e1373f3064a173e04a.
- Development slice: one fold, not five. KFold with 5 splits, shuffle on, split seed 0, fold index 0 (5525 training rows, 1382 test rows). The paper's fold seed is not stated on the pages read.
- Threshold guessing: ThresholdGuessBinarizer with 20 trees of depth 3, learning rate 0.1, random_state 0, column elimination on, fit on the training fold only.
- Lower-bound guessing: reference labels from a GradientBoostingClassifier with the same settings, fit on the binarized training fold, as in the repository README example. The repository's examples/compas.py omits y_ref; we pass it.
- Depth limit 5 is depth_budget = 5. The wrapper counts a root-only tree as depth 0, so depth_budget = d allows d levels of splits; Figure 7a (depth limit 3, three levels of splits) agrees with this reading. The run records the realised depth.
- λ = 0.001, above 1/N (about 0.00018), so the wrapper does not raise it.
- Solver time limit 600 s per fit (the paper's limit was 1800 s).

## Tolerance

Stated before running. One fold with a different seed and package version can sit further from the five-fold mean than the paper's spread, so the bands are wider than ±0.003 and ±0.013.

- Training accuracy of GOSDT+th+lb: 0.678 to 0.698 (0.688 ± 0.010).
- Test accuracy of GOSDT+th+lb: 0.651 to 0.711 (0.681 ± 0.030).
- Ordering: GOSDT+th+lb and GOSDT+th training errors differ by at most 6 of 5525 rows (about 0.001 of training accuracy), and both trees have depth at most 5.
- Both fits finish inside the 600 s limit with status other than timeout.
- Run time is recorded but is not a fidelity criterion: this is not a wall-clock study and the hardware differs.

## Verdict

Filled after the run, below.

Run 2026-12-02, development slice only (split seed 0, fold 0), actual local execution. Receipt: results/dev/receipt-s0-f0.json.gz; per-arm rows: results/dev/arms.jsonl; 76.9 s wall for 4 fits. An earlier attempt crashed before any fit finished (scikit-learn 1.9.1 no longer accepts the force_all_finite argument the gosdt 1.0.4 wrapper passes); it is kept in results/dev-failed-1. The lockfile now pins scikit-learn 1.5.2, numpy 2.1.3, pandas 2.2.3 and pytest 8.3.4, so the library versions listed under Ours were replaced before the run that counts.

- GOSDT+th+lb: 1725 training errors of 5525 (training accuracy 0.6878), test accuracy 0.6852 on 1382 rows, 9 leaves, depth 5, status converged, solver 13.75 s.
- GOSDT+th: the same 1725 errors, test accuracy 0.6852, 9 leaves, depth 5, converged, solver 21.12 s.
- Against the tolerance: training accuracy 0.6878 is inside 0.678 to 0.698; test accuracy 0.6852 is inside 0.651 to 0.711; the two arms differ by 0 training errors (limit 6); both depths are 5; neither timed out.
- Run time, descriptive only: the lower-bound guess was faster on this fold (13.75 s against 21.12 s), the same direction as Table 6 (25.94 s against 34.807 s).
- Theorem 4.3 bound on this fold, with the GOSDT+th tree as the comparison tree: 0.3520, against an objective of 0.3212 for the guessed tree. It holds.

Verdict: within tolerance on the one development fold. This is one fold under a different split seed and package version, so it says the pipeline reproduces the reported ordering and level, not that it matches any printed fold.

# Exposure ledger

What was run and looked at before the seal. Only the development slice was touched.

| when (2026-12-02) | data touched | what was seen | effect on the design |
|---|---|---|---|
| attempt 1 | split seed 0, fold 0 | crash in predict: scikit-learn 1.9.1 rejects force_all_finite | pinned scikit-learn 1.5.2, numpy 2.1.3, pandas 2.2.3, pytest 8.3.4; failed run kept in results/dev-failed-1 |
| attempt 2 | split seed 0, fold 0 | baseline arms (th, th+lb at dose 0) and doses 0.1 and 0.3; per-arm rows in results/dev/arms.jsonl | dose 0.1 already collapsed the tree to 2 leaves and 0.3 to a root-only tree, so the grid was widened to 0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.3 to place cells on both sides of the root crossing |
| after attempt 2 | none | none | corruption changed from Generator.choice to a prefix of one permutation, so larger doses flip a superset of smaller ones; the dev rows for 0.1 and 0.3 used the earlier choice-based draw |
| smoke test | split seed 0, fold 0 | final fit_fold.py at dose 0.3 only (results/dev-smoke): control tree again 1725 errors and 9 leaves, dose 0.3 again a root-only tree | none; confirms the final script runs end to end |

The evaluation cohort (split seed 1, folds 0 to 4) has not been loaded, split or fit.

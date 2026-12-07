# Substance

## What an expert learns

On COMPAS with GOSDT at λ = 0.001 and depth limit 5, comparing the corrupted reference's root bound e(p) + λ with the no-guess optimum predicted whether lower-bound guessing cost objective in 36 of 38 classified cells (15 of 15 ties below the crossing, 21 of 23 gaps above it), and both misses came at dose 0.02, the lowest dose past the 0.005 band.

## Strongest objection

Half of the test is close to built in, and the other half rests on few independent units. By the rule the protocol states, a subproblem counts as solved once a subtree reaches its guessed bound, so when the root bound sits under the optimum the guess cannot close the search at the root. Ties below the crossing therefore test little beyond that mechanism, and they still include 6 of 15 cells whose trees differ from the control by 6 or 12 training errors, absorbed by the 0.001 margin that this study chose. The informative count is 21 of 23 above the crossing, from 5 folds of one split that share training rows, with a lower interval end of 0.72. All corruption is synthetic flips of correct labels on one dataset, so the result does not tell a practitioner which real reference models are weak enough to hurt.

## Auditor verdict

Accept (auditor, 2026-12-02). Every claim traced to its evidence, and a recompute from results/evaluation/arms.jsonl, written apart from the package code, gave the same 15 of 15 ties, 21 of 23 gaps, 2 band cells and 36 of 38 correct calls. The objection above stands, so the result is modest: the test that carries weight is the 21 of 23 above the crossing, and its limits (interval down to 0.72, synthetic flips, one dataset) are stated in FINDINGS.md and in the site's Methods and limits section. It is not thin: the rule was stated and sealed before the evaluation folds ran, and it could have failed.

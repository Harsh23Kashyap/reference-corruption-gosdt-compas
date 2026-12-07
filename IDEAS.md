# Ideas

## Candidates

1. Reference-label corruption as a dose for lower-bound guessing (chosen). Hold the thresholds fixed (guessed from the 20-tree, depth-3 reference on each training fold), then flip the reference label on a random fraction p of the training points the reference gets right, and compare GOSDT with that corrupted lower-bound guess against GOSDT with no lower-bound guess on the same features. Only the guessed lower bounds change.
2. Natural weak references on COMPAS. Replace the reference by 40 stumps, 5 stumps or one stump and measure the same gap. Closer to the paper's Section 5.3 setting, but the threshold set changes with the reference unless it is pinned separately, so threshold and lower-bound effects mix.
3. Fold-by-fold audit of Corollary 4.3.1: compare the guessed tree's objective with the full-data ensemble loss L(T) plus λ times the leaves of a matching tree. Needs a tree that matches the reduced ensemble's predictions, which the wrapper does not produce, so the comparison tree would have to be built by hand.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the same paper's Section 5.3 and Appendix D (When Guesses are Wrong), where a reference of 40 decision stumps on Spiral, at about 0.75 accuracy, gave worse sparsity and accuracy tradeoffs than no guessing. No citing or later paper was opened.

## Chosen hypothesis

Mechanism (Section 4.3): the guessed lower bound of a subproblem is (points in it the reference misclassifies) / N + λ, and a subproblem counts as solved once a subtree reaches an objective at or below that bound. Flipping correct reference labels raises every guessed bound and leaves the features alone.

Hypothesis: at the root, while the guessed bound e(p) + λ stays below R_th (the objective of the tree found without the lower-bound guess, e(p) the corrupted reference's training error), the stop rule cannot fire on a worse tree and the gap ΔR(p) = R(guessed tree) minus R_th stays within 0.001. Once e(p) + λ exceeds R_th by more than 0.005, the search can stop on a worse tree and ΔR(p) exceeds 0.001.

Outcomes that can be told apart:

- A, root rule holds: ties in at least 90 percent of the cells below the crossing and gaps in at least 90 percent of the cells above it.
- B, early gaps: more than 10 percent of the cells below the crossing show a gap. Subproblem bounds deeper in the tree bind before the root's does.
- C, late or absent gaps: more than 10 percent of the cells above the crossing tie. The search reaches the optimum before the looser stop rule bites.
- B and C can both occur and are reported separately. The Theorem 4.3 bound must hold in every cell whatever the outcome.

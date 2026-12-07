# Gap

Paper: Fast Sparse Decision Tree Optimization via Reference Ensembles (McTavish, Zhong, Achermann, Karimalis, Chen, Rudin, Seltzer; AAAI 2022; arXiv 2112.00798v7). Quick depth: built from the sections listed in READ_COVERAGE.json.

## Demonstrated

- Three guesses taken from a gradient-boosted reference ensemble (threshold guessing, depth guessing, lower-bound guessing) let GOSDT find sparse trees in seconds on seven datasets (Table 1), where the unguessed search hits the 1800 s limit on several of them (Figure 1, Table 4).
- COMPAS (6907 rows, 7 features), λ = 0.001, depth limit 5, reference of 20 trees of depth 3 (Table 6): GOSDT with threshold and lower-bound guessing reaches training accuracy 0.688 ± 0.003 and test accuracy 0.681 ± 0.013 in 25.94 ± 9.083 s; without the lower-bound guess the accuracy is the same at three decimals and the time is 34.807 ± 15.298 s.
- Theorem 4.3 and Corollary 4.3.1 bound how far the guessed tree's objective can sit above the reference model's loss. The bound grows with the number of training points the reference misclassifies.
- Assumption stated by the authors (Section 5.3, Appendix D): the guarantees help only when the reference is strong. Their one worked case of a weak reference is Spiral with 40 decision stumps (about 0.75 accuracy).

## Reproducible here

- The code is a BSD 3-Clause wheel (gosdt 1.0.4), COMPAS ships with the code, and a full-size fold runs on one laptop thread.
- Development slice (one fold of five, split seed 0): GOSDT with threshold guessing alone and with lower-bound guessing returned the same tree, 1725 training errors of 5525 (training accuracy 0.688), 9 leaves, depth 5, test accuracy 0.685 on 1382 rows. Solver time 21.1 s without and 13.8 s with the lower-bound guess. BASELINE_FIDELITY.md has the tolerance check.
- Not reproducible at this depth: the paper's fold seed (not stated on the pages read), the 2022 code version, and the timed-out no-guessing runs (1800 s each).

## Weakness

- The paper's evidence that a weak reference hurts is one dataset and one natural weak reference, and it changes the thresholds and the lower bounds together. How much reference error the lower-bound guess alone absorbs is not measured.
- No fold-by-fold check of the Theorem 4.3 bound appears on the pages read.
- The ± spread in Tables 4 and 6 is not defined, and the fold seed is not given, so a single fold cannot be matched to a printed row.

## Prior work

- Closest work met in the reading: Section 5.3 and Appendix D of the same paper (When Guesses are Wrong). It shows the weak-reference failure on Spiral but does not separate the lower-bound guess from the threshold guess and does not vary reference error as a dose.
- Later work and citing papers were not searched (quick depth).

## Outcomes

- Useful: a measured dose-response, on COMPAS with thresholds held fixed, of the objective gap between GOSDT with and without the lower-bound guess as reference error rises, plus a test of whether a simple root-bound rule predicts where the gap starts.
- Tie: no gap above the tie margin at any dose up to 0.1, which would mean the lower-bound guess absorbs that much reference error on COMPAS.
- Failure: the paper's ordering does not reproduce on an evaluation fold (lower-bound guessing changes the tree at dose 0), a control fit times out, or a cell violates the Theorem 4.3 bound. A bound violation would be reported as an implementation discrepancy, not dropped.

# Claims

Every sentence and number meant for the site or the email, with its evidence label and the files behind it. claims.json holds the same entries in machine form. Labels follow the package standard: a clean rerun label means the first run was re-run in the same locked environment with caches off and matched exactly. The environment was not rebuilt, so no claim is labelled fresh reproduced.

## C1

Below the crossing, where the corrupted reference's root bound stays under the no-guess optimum, the guessed tree tied the control in 15 of 15 cells (rate 1.00, 95 percent interval 0.78 to 1.00).

- Label: clean rerun
- Evidence: results/primary.json#/primary/tie_rate_below, results/extension-validation.json#/recomputed/primary_endpoint/tie_rate_below, results/rerun.json#/primary_rerun/tie_below
- Display values: 15, 15, 1.00, 95, 0.78, 1.00

## C2

Above the crossing, where the root bound passes the optimum by more than 0.005, the guessed tree lost objective in 21 of 23 cells (rate 0.913, 95 percent interval 0.72 to 0.99).

- Label: clean rerun
- Evidence: results/primary.json#/primary/gap_rate_above, results/extension-validation.json#/recomputed/primary_endpoint/gap_rate_above, results/rerun.json#/primary_rerun/gap_above
- Display values: 0.005, 21, 23, 0.913, 95, 0.72, 0.99

## C3

By the protocol's rule this is outcome A: both rates reach 0.90, with 15 below and 23 above cells against a precision floor of 8 on each side.

- Label: clean rerun
- Evidence: results/primary.json#/outcome, results/primary.json#/primary/precision_floor_met, results/rerun.json#/primary_rerun/outcome, PROTOCOL.md
- Display values: 0.90, 15, 23, 8

## C4

The root comparison predicted the result in 36 of 38 classified cells, and both misses came at dose 0.02, the lowest dose past the band.

- Label: clean rerun
- Evidence: results/primary.json#/counts, results/primary.json#/cell_rows
- Display values: 36, 38, 0.02

## C5

2 cells fell inside the 0.005 band and are left out of both rates.

- Label: clean rerun
- Evidence: results/primary.json#/counts/band
- Display values: 2, 0.005

## C6

2 of 23 above cells tie (0.087), under the more than 0.10 that outcome C needs, so one more tie would have met it.

- Label: clean rerun
- Evidence: results/primary.json#/counts/above_tie, results/primary.json#/outcome/C_late_or_absent_gaps, PROTOCOL.md
- Display values: 2, 23, 0.087, 0.10

## C7

The cohort is 5 folds of one 5-fold split of COMPAS (6907 rows), each fit at 8 doses of reference corruption from 0 to 0.3, for 40 cells.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json, results/primary.json#/cells
- Display values: 5, 5, 6907, 8, 0, 0.3, 40

## C8

The setup is GOSDT 1.0.4 with threshold guessing held fixed, λ = 0.001, depth limit 5, and reference labels from gradient boosting with 20 trees of depth 3.

- Label: locally frozen
- Evidence: PROTOCOL.md, environment/uv.lock
- Display values: 1.0.4, 0.001, 5, 20, 3

## C9

A tie means the two objectives differ by at most 0.001, one leaf's penalty or about 5.5 training errors.

- Label: locally frozen
- Evidence: PROTOCOL.md
- Display values: 0.001, 5.5

## C10

With the uncorrupted reference, the guessed tree tied the control in 5 of 5 folds, against a target of at least 4.

- Label: clean rerun
- Evidence: results/primary.json#/dose0_paper_ordering, results/extension-validation.json#/recomputed
- Display values: 5, 5, 4

## C11

At dose 0, mean training accuracy was 0.6890 and mean test accuracy 0.6745 over 5 folds, against 0.688 and 0.681 in Table 6 of the paper.

- Label: clean rerun
- Evidence: results/primary.json#/dose0_paper_ordering, BASELINE_FIDELITY.md, SOURCES.md
- Display values: 0, 0.6890, 0.6745, 5, 0.688, 0.681, 6

## C12

All 5 control fits converged, with mean training accuracy 0.6897 and mean test accuracy 0.6745.

- Label: clean rerun
- Evidence: results/evaluation/arms.jsonl, results/primary.json#/solver_seconds/control, results/rerun.json#/matched
- Display values: 5, 0.6897, 0.6745

## C13

At dose 0.1 the tree had 2 leaves in 5 of 5 folds, and at dose 0.3 it was the root alone in 5 of 5 folds, with training accuracy 0.535 to 0.541.

- Label: clean rerun
- Evidence: results/primary.json#/cell_rows
- Display values: 0.1, 2, 5, 5, 0.3, 5, 5, 0.535, 0.541

## C14

The Theorem 4.3 bound held in 40 of 40 cells.

- Label: clean rerun
- Evidence: results/primary.json#/theorem43_violations, results/primary.json#/cell_rows, results/extension-validation.json#/checks
- Display values: 4.3, 40, 40

## C15

3 of 40 dosed fits stopped with the gosdt warning that the result may not be optimal, and all 3 are below cells that tied.

- Label: clean rerun
- Evidence: results/primary.json#/non_converged_fits, results/rerun.json#/also_compared_outside_the_rule
- Display values: 3, 40, 3

## C16

Counting only exact equality of objective as a tie, which the protocol does not do, 9 of 15 below cells tie.

- Label: clean rerun
- Evidence: results/primary.json#/cell_rows
- Display values: 9, 15

## C17

A separately written validator passed 31 of 31 checks and rejected 12 of 12 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 31, 31, 12, 12

## C18

A clean rerun matched the first run exactly in 45 of 45 rows and 40 of 40 cells.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/rows_compared, results/rerun.json#/cells_compared
- Display values: 45, 45, 40, 40

## C19

The gap-rate interval reaches down to 0.72, so 5 folds do not rule out a true gap rate under 0.90.

- Label: clean rerun
- Evidence: results/primary.json#/primary/gap_rate_above
- Display values: 0.72, 5, 0.90

## C20

The corruption is synthetic, random flips of reference labels that were correct, on one dataset with one λ, one depth limit and one reference model.

- Label: locally frozen
- Evidence: PROTOCOL.md

## C21

Natural weak references, the Corollary 4.3.1 audit, other depth limits, other λ values and other datasets were not run.

- Label: unrun
- Evidence: PROTOCOL.md, FINDINGS.md
- Display values: 4.3.1

## C22

Below the crossing, 6 of 15 tied cells hold a tree that differs from the control by 6 or 12 training errors, inside the 0.001 margin.

- Label: clean rerun
- Evidence: results/primary.json#/cell_rows, results/evaluation/arms.jsonl, results/rerun.json#/matched
- Display values: 6, 15, 6, 12, 0.001

## Notes for later stages

- C4, C16 and C22 are counts taken from results/primary.json cell rows. The validator recomputed every cell row but not these three counts, and the protocol defines none of them.
- C14 rests on the recorded bound values. The validator checked them against the recorded numbers and their decomposition but could not re-derive the bound from raw labels, because per-row predictions are not stored.
- C11 compares a mean over 5 folds of split seed 1 with the paper's 5-fold mean on an unstated seed. Show it as a level check, never as a matched fold.
- The paper citation (McTavish et al., AAAI 2022, arXiv 2112.00798v7) and the names Table 6, Theorem 4.3 and Corollary 4.3.1 are bibliographic or structural. Their numbers go in website/claims-allow.txt, with SOURCES.md as the source.
- No result here contradicts the paper, so sensitive_finding is false in LOCAL_STATUS.json.

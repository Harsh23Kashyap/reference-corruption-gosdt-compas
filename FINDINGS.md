# Findings

Question: on COMPAS, how much reference error can lower-bound guessing in GOSDT absorb before the tree it returns gets worse, and does a root-level rule predict where that starts? Paper: McTavish et al., "Fast Sparse Decision Tree Optimization via Reference Ensembles" (AAAI 2022, arXiv 2112.00798v7), Section 4.3.

Setup: GOSDT 1.0.4 from PyPI with threshold guessing held fixed, λ = 0.001, depth limit 5, reference labels from gradient boosting (20 trees of depth 3). All 5 folds of one 5-fold split (split seed 1) were each fit at 8 doses of reference corruption (0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1 and 0.3), for 40 fold-dose cells. Dose p flips that share of the reference labels that were correct. The rule compares the corrupted reference's root bound, e(p) + λ, with R_th, the objective of the tree found on the same fold with no lower-bound guess. ΔR is the guessed tree's objective minus R_th. A tie is |ΔR| ≤ 0.001, one leaf's penalty or about 5.5 training errors.

## Primary result

The root rule held by the protocol's test (outcome A).

- Below the crossing (e(p) + λ under R_th), the guessed tree tied the control in 15 of 15 cells (rate 1.00, Clopper-Pearson 95 percent interval 0.78 to 1.00).
- Above the crossing (e(p) + λ more than 0.005 over R_th), it lost objective in 21 of 23 cells (rate 0.913, interval 0.72 to 0.99).
- 2 cells fell inside the 0.005 band and are left out of both rates (folds 0 and 2, dose 0.02).
- The precision floor of 8 cells a side was met (15 below, 23 above). Outcome B, early gaps, did not occur: 0 of 15 below cells show a gap. Outcome C, late or absent gaps, did not occur either: 2 of 23 above cells tie (0.087, against a threshold of more than 0.10). One more tie would have met it.

## Control

The control is GOSDT with the same thresholds and no lower-bound guess, fit once per fold. All 5 control fits converged, with objectives from 0.3161 to 0.3252. Over the 5 folds its mean training accuracy was 0.6897 and its mean test accuracy 0.6745.

At dose 0 (the uncorrupted reference, which is the paper's GOSDT+th+lb arm) the guessed tree tied the control in 5 of 5 folds, against a target of at least 4. Its mean training accuracy was 0.6890 and its mean test accuracy 0.6745. Table 6 of the paper reports 0.688 and 0.681 for this arm on COMPAS.

The tree shrinks as the dose grows. At dose 0.05 it had 5 to 7 leaves and ΔR of 0.0026 to 0.0074. At dose 0.1 it had 2 leaves in 5 of 5 folds, ΔR of 0.034 to 0.041 and training accuracy of 0.642 to 0.650. At dose 0.3 it was the root alone in 5 of 5 folds, with ΔR of 0.140 to 0.148 and training accuracy of 0.535 to 0.541.

The Theorem 4.3 bound held in 40 of 40 cells. Above cells used between 0.005 and 0.681 of the slack that bound allows.

## What failed

- 3 of 40 dosed fits ended with status NON_CONVERGENCE and the gosdt warning that the result may not be optimal: fold 1 at dose 0, and fold 3 at doses 0.005 and 0.01. They stopped after 20.5 to 25.9 solver seconds, far under the 600 s limit. All 3 are below cells that tie. They are neither crashes nor timeouts, so the protocol's failure rule does not apply. They are counted as recorded, and the clean rerun gave the same 3 statuses.
- Both above-crossing ties are at dose 0.02, the lowest dose on that side: fold 1 (root bound 0.0051 over R_th, ΔR +0.00046) and fold 4 (0.0061 over, ΔR +0.00017). The rule misses just past the band edge.
- A tie is judged on the objective alone, so a tied tree can differ from the control. At dose 0, folds 3 and 4 returned a different tree from the control, with 1 and 2 fewer leaves and 6 and 12 more training errors (ΔR +0.00009 and +0.00017). In fold 0 the dose-0 tree has the control's training errors and leaf count but test accuracy 0.6534 against the control's 0.6577. If only cells with ΔR of exactly 0 counted as ties, which the protocol does not do, 9 of 15 below cells would tie.
- Two earlier attempts failed and are kept. The first development run crashed under scikit-learn 1.9.1, which rejects the force_all_finite argument that the gosdt 1.0.4 wrapper passes (results/dev-failed-1). The lockfile moved to scikit-learn 1.5.2 before the run that counts. The first clean-rerun attempt was stopped after a 15-minute wait for a heavy slot, before any fit started (results/rerun.log). The second attempt ran.

## Checks

- Separately implemented local validation (validate/validate_extension.py, which imports nothing from the study code): 31 of 31 checks passed, 12 of 12 planted corruptions were rejected, and the recomputed rates match the first run.
- Clean rerun: 45 of 45 rows and 40 of 40 cells matched exactly on training errors, leaves, depth and cell class, with 0 differences in 12 further deterministic fields. Timings were excluded. It used the same locked environment with bytecode and caches turned off. The environment was not rebuilt.

## Limits

- One dataset (COMPAS as bundled with the code at commit b9116d0, 6907 rows), one λ (0.001), one depth limit (5) and one reference model (gradient boosting, 20 trees of depth 3).
- The corruption is synthetic: random flips of reference labels that were correct. It does not show which natural weak references are safe.
- The 5 folds come from one split and share training rows, and the 8 cells of a fold share one control fit and one permutation. The intervals count cells as independent draws, so they understate the uncertainty. Even so, the gap-rate interval reaches down to 0.72, so 5 folds do not rule out a true gap rate under 0.90.
- This study chose the tie margin (0.001) and the band width (0.005). The dose grid was widened to the 8 doses above after the development fold showed doses 0.1 and 0.3 collapsing the tree. That change was logged in results/exposure-ledger.md before the protocol was sealed.
- The code is gosdt 1.0.4 from PyPI, not the 2022 code the paper ran, and the paper's fold seed is not stated on the pages read, so no fold matches a printed fold. Dose-0 mean test accuracy (0.6745) sits 0.0065 under the 0.681 in Table 6, inside the ± 0.013 the table reports, a spread its caption does not define. The paper's ordering holds on this cohort (5 of 5 folds tied), so this level difference is reported as a difference in setup.
- The validator did not re-derive the Theorem 4.3 bound from raw labels, because per-row predictions are not stored.
- Solver seconds come from one laptop and are descriptive only.

## Unrun

None of these has a command yet. Each needs new code or a new protocol.

- Natural weak references in place of synthetic flips, and the Corollary 4.3.1 audit (IDEAS.md candidates 2 and 3).
- GOSDT with no guessing at all (the paper allowed 1800 s per fit), other depth limits, other λ values and other datasets.
- The Figure 7 tree spot check, which needs the paper's unstated fold seed.
- A rerun in a rebuilt environment.

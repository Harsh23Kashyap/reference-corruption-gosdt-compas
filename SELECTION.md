# Paper selection

Checked 2026-12-02. Quick depth: at most two candidates, and the first one that passes the feasibility gate is chosen. Gate: CPU-only Apple laptop, free tools, pip or npm code, public data, and a primary experiment that fits in about 15 minutes per run (30 minutes with its clean rerun), at a scale where the effect still shows.

## Candidate 1: Fast Sparse Decision Tree Optimization via Reference Ensembles

- Venue and year: AAAI 2022, Proceedings of the AAAI Conference on Artificial Intelligence 36(9), 9604-9613, DOI 10.1609/aaai.v36i9.21194 (citation as given in the code repository README). Open copy: arXiv 2112.00798v7, 6 Jul 2022, https://arxiv.org/abs/2112.00798, arXiv non-exclusive distribution license.
- Authors, from page 1 of arXiv v7: Hayden McTavish (University of British Columbia, UC San Diego), Chudi Zhong (Duke), Reto Achermann (UBC), Ilias Karimalis (UBC), Jacques Chen (UBC), Cynthia Rudin (Duke), Margo Seltzer (UBC). Seltzer is author 7 of 7, with a UBC affiliation and a cs.ubc.ca address.
- Code: https://github.com/ubc-systopia/gosdt-guesses, commit b9116d0 (2025-05-19). LICENSE file read: BSD 3-Clause, copyright Zhong, McTavish, Lin, Karimalis, Seltzer, Rudin, UBC and Duke. The README names this repository as the canonical implementation of this paper. PyPI release gosdt 1.0.4 ships macOS arm64 wheels for CPython 3.9 to 3.12, so installation needs no compiler. The paper's own experiment harness (https://github.com/ubc-systopia/tree-benchmark) was not opened.
- Data: COMPAS (6907 samples, 7 features, 134 binary features in Table 1) ships in the repository as datasets/compas.csv. Its upstream, the ProPublica compas-analysis repository, has no LICENSE file (HTTP 404 for LICENSE on the default branch, checked 2026-12-02), and Appendix B.1 of the paper states: "All the datasets, except spiral, are publicly available, without license." The two coupon datasets (Takeaway, Restaurant) also ship in the repository; its datasets README says the UCI original carries CC BY 4.0. Raw COMPAS rows stay out of public files.
- Feasibility gate:
  - Authorship: pass (last author, UBC).
  - Access: pass (arXiv PDF, 34 pages).
  - Artifact: pass (pip wheel, BSD 3-Clause, Python wrapper of 1220 lines).
  - Data: pass (COMPAS in the repository; no license on the upstream, recorded above).
  - Compute fit: pass, estimated. Table 6 reports 25.94 ± 9.083 s of training time for GOSDT with threshold and lower-bound guessing on COMPAS at depth limit 5, λ = 0.001, reference model of 20 depth-3 trees, on one thread of a 2.1 GHz Xeon E5-2683 v4. Five folds at depth limits 2 to 5 should total a few minutes here. This is an estimate from the paper, not a measurement on this laptop. The no-guessing baseline hit the paper's 1800 s limit, so it is out of scope or capped.
  - Scale: pass. Full COMPAS fits in memory; no downscaling needed.
  - Not a wall-clock study: the endpoint to reproduce is training accuracy, test accuracy and leaf count; run time would be descriptive only.
- Substance scores (judgment, out of 100): scientific value 23/30 (optimal sparse trees in seconds where the unguessed search times out, with a stated bound, Corollary 4.3.1, on how far the guessed tree can fall below the reference model); centrality 19/25 (last author; machine learning is one of her three listed research areas, while her own page calls her "a systems person"); headroom 14/20 (the bound is checkable fold by fold with the released code, and no per-fold check of it was found on the pages read); scale invariance 14/15 (full dataset at full size); application and fit 8/10 (pip wheel, public data in the repository). Total 78.

## Candidate 2: Learning Certifiably Optimal Rule Lists for Categorical Data

- Venue and year: Journal of Machine Learning Research 18(234), 1-78, 2018 (as cited in candidate 1's references); short version at KDD 2017. Open copy: arXiv 1704.01701v4, 3 Aug 2018, https://arxiv.org/abs/1704.01701.
- Authors, from the arXiv metadata: Elaine Angelino, Nicholas Larus-Stone, Daniel Alabi, Margo Seltzer, Cynthia Rudin. Seltzer is author 4 of 5. Affiliations were not checked, because the PDF was not opened once candidate 1 had passed.
- Code: https://github.com/corels/corels and https://github.com/corels/pycorels; both LICENSE files read: GNU GPL version 3. PyPI corels 1.1.29 is a source distribution only, so pip compiles a C++ extension at install time.
- Data: ProPublica COMPAS (no LICENSE file upstream, as above); the other datasets were not checked.
- Feasibility gate: not completed. Affiliation unchecked, and the install step compiles C++, which the quick-depth rules ask to avoid.
- Substance scores (provisional, from the arXiv metadata and license files only): scientific value 25/30, centrality 20/25, headroom 9/20, scale invariance 13/15, application and fit 5/10. Total 72.

## Chosen paper

Chosen paper: Fast Sparse Decision Tree Optimization via Reference Ensembles (McTavish, Zhong, Achermann, Karimalis, Chen, Rudin, Seltzer; AAAI 2022; arXiv 2112.00798v7).

Why it won: it is the first candidate to pass every gate item. It installs from a prebuilt wheel, its data ships with the code, and its main accuracy and sparsity numbers do not depend on wall-clock timing. Candidate 2 needs a C++ compile at install and was not screened further.

Result to reproduce: the COMPAS rows of Table 6 and the starred points of Figure 1 (GOSDT with threshold and lower-bound guessing, λ = 0.001, reference GBDT of 20 depth-3 trees, five folds), with the fold-2 trees of Figure 7 as a spot check. The later design stage fixes the endpoint and tolerance.

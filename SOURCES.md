# Sources

All checked 2026-12-02.

## Paper

- McTavish, Zhong, Achermann, Karimalis, Chen, Rudin, Seltzer. "Fast Sparse Decision Tree Optimization via Reference Ensembles." arXiv 2112.00798v7 (6 Jul 2022), https://arxiv.org/abs/2112.00798, PDF https://arxiv.org/pdf/2112.00798, sha256 605787948e9c612b9126c25bddc322e6d0c34d76b6cd09f8aa62cdb2bed02c42, 34 pages. License: arXiv non-exclusive distribution 1.0. Used for the method, the evaluation setup and every reported number. Local copy: cache/papers/arxiv-2112.00798.pdf.
- Published version: Proceedings of the AAAI Conference on Artificial Intelligence 36(9), 9604-9613, DOI 10.1609/aaai.v36i9.21194. Cited from the code README; not opened.

## Code

- https://github.com/ubc-systopia/gosdt-guesses, commit b9116d0557613dc42ff1fcefcf0bc0be91db1620 (2025-05-19), shallow clone. License: BSD 3-Clause (LICENSE file read). Used for the reproduced code path: README.md, examples/compas.py, src/gosdt/_threshold_guessing.py, src/gosdt/_classifier.py. Local copy: cache/repos/gosdt-guesses.
- PyPI gosdt 1.0.4, https://pypi.org/project/gosdt/. License metadata: BSD 3-Clause. Wheels for macOS arm64 (CPython 3.9 to 3.12), macOS x86_64, Linux x86_64 and Windows. Used to confirm the install needs no compiler. Not installed in this stage.
- https://github.com/ubc-systopia/tree-benchmark: the paper's experiment harness, named in its Code Availability section. Not opened.

## Data

- datasets/README.md in the gosdt-guesses repository (same commit): names the source and license of each bundled dataset.
- COMPAS: bundled as datasets/compas.csv; upstream https://github.com/propublica/compas-analysis (compas-scores-two-years.csv). No LICENSE file upstream (HTTP 404 for LICENSE on the default branch). The paper (Appendix B.1) calls its datasets "publicly available, without license". Used as the reproduction dataset.
- In-vehicle coupon recommendation (Takeaway and Restaurant subsets): bundled as datasets/coupon_carryout.csv and datasets/coupon_rest20.csv; upstream https://archive.ics.uci.edu/dataset/603/in+vehicle+coupon+recommendation, CC BY 4.0 according to the repository README (the UCI page itself was not opened).

## Candidate 2 sources

- Angelino, Larus-Stone, Alabi, Seltzer, Rudin. "Learning Certifiably Optimal Rule Lists for Categorical Data." arXiv 1704.01701v4 (3 Aug 2018), https://arxiv.org/abs/1704.01701; JMLR 18(234), 2018. Metadata only.
- https://github.com/corels/corels and https://github.com/corels/pycorels: LICENSE files read, GNU GPL version 3.
- PyPI corels 1.1.29, https://pypi.org/project/corels/: source distribution only.

## Professor page

- https://www.cs.ubc.ca/people/margo-seltzer: title and listed research areas, used to confirm the author's affiliation.

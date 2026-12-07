# Data and licenses

## This study

Code and text written for this study (src/, scripts/, tests/, validate/, website/ and the documents) are under the MIT License in LICENSE. gosdt is BSD 3-Clause, which permits this.

## Paper

McTavish, Zhong, Achermann, Karimalis, Chen, Rudin and Seltzer, "Fast Sparse Decision Tree Optimization via Reference Ensembles", arXiv 2112.00798v7 (https://arxiv.org/abs/2112.00798), under the arXiv non-exclusive distribution license 1.0. The PDF is not included here. Numbers quoted from it (Table 6, Theorem 4.3, Corollary 4.3.1) are cited in SOURCES.md.

## Software

- gosdt 1.0.4 from PyPI (https://pypi.org/project/gosdt/), built from https://github.com/ubc-systopia/gosdt-guesses, BSD 3-Clause. environment/uv.lock pins it, together with scikit-learn 1.5.2, numpy 2.1.3 and pandas 2.2.3. No gosdt file is copied into this package.
- Vite and TypeScript (MIT and Apache-2.0) build the site and are installed by npm from website/package-lock.json. THIRD_PARTY_NOTICES.md lists what ships.

## Data

- COMPAS, as bundled in gosdt-guesses at commit b9116d0557613dc42ff1fcefcf0bc0be91db1620 (datasets/compas.csv, 6907 rows, sha256 ad622044b3aedb8bcd238d6e1c702b11a69c743b843d80e1373f3064a173e04a). Its upstream is https://github.com/propublica/compas-analysis, which has no license file. The paper (Appendix B.1) describes its datasets as publicly available without license.
- The file is not included here. The results hold per-arm counts, accuracies, objectives, leaf counts and depths, and the site data is projected from those. No COMPAS row is copied.
- COMPAS holds records about real defendants: sex, age, juvenile and prior counts, charge degree, and two-year recidivism as the label (the paper's Appendix B.2). This study uses it only because the paper does, as a benchmark for tree search, and draws no conclusion about people or about recidivism prediction.

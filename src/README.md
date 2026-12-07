# src

`core.py` holds the study code that the scripts and tests share: loading COMPAS (it stops unless the file's sha256 matches), the reference corruption (dose p flips that share of the reference labels that were correct), tree shape counts, the objective and the Theorem 4.3 bound.

It is one of the 7 files sealed in results/freeze.json, so it must not be edited. Check the seal from the package folder with `PYTHONPATH=../../toolkit python3 -B -m prt check-seal .`.

The data path is `../../cache/repos/gosdt-guesses/datasets/compas.csv` relative to the package folder. README.md in the package folder gives the commands that fetch it.

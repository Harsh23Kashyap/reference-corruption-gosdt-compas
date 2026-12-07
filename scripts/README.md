# scripts

Run each from the package folder with the venv in environment/.venv.

- `fit_fold.py --split-seed S --fold F`: fits the control and every dose on one fold and prints one JSON line per arm. The runners call it under a receipt. Sealed.
- `runner.py dev` or `runner.py evaluate`: runs the development slice or the sealed cohort into results/dev or results/evaluation. `evaluate` refuses to run without the seal or with a changed sealed file, and both refuse to overwrite an existing output folder. Sealed.
- `primary.py [--arms results/evaluation/arms.jsonl] [--out results/primary.json]`: the primary endpoint and secondary measures as PROTOCOL.md defines them. It needs scipy, so run it with `environment/.venv/bin/python`.
- `rerun_clean.py`: repeats the sealed cohort into results/rerun with bytecode reads and writes off. It refuses to run if results/rerun exists.

`runner.py` and `rerun_clean.py` import receipt helpers from the `prt` toolkit at `../../toolkit`. The full run takes about 6 to 10 minutes of fold time on one laptop.

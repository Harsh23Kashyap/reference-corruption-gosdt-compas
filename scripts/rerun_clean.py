"""Clean rerun of the sealed evaluation cohort into results/rerun with bytecode reads and writes off.

Same locked venv and the same sealed fit_fold.py as the first run. PYTHONPYCACHEPREFIX points at an empty
directory and -B stops writes, so every module (package code and site-packages) is compiled from source.
"""
import json
import os
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
FIT = os.path.join(PKG, "scripts", "fit_fold.py")
OUT = os.path.join(PKG, "results", "rerun")
FOLDS = [(1, f) for f in range(5)]


def count_files(path):
    return sum(len(files) for _, _, files in os.walk(path))


def main():
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"refusing to run: sealed files changed: {changed}")
    if os.path.exists(OUT):
        raise SystemExit("refusing to overwrite existing results in results/rerun")
    os.makedirs(OUT)
    scratch = os.path.join(OUT, "scratch")
    pycache, xdg = os.path.join(scratch, "pycache"), os.path.join(scratch, "xdg-cache")
    os.makedirs(pycache)
    os.makedirs(xdg)
    env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp"), "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPYCACHEPREFIX": pycache, "PYTHONNOUSERSITE": "1", "XDG_CACHE_HOME": xdg}
    versions = subprocess.run(
        [PY, "-B", "-c", "import sys, importlib.metadata as m; print(sys.version.split()[0]); "
         "print(' '.join(f'{p}=={m.version(p)}' for p in ('gosdt', 'scikit-learn', 'numpy', 'pandas', 'scipy')))"],
        capture_output=True, text=True, env=env, cwd=PKG).stdout.split("\n")
    record = {"started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "python": PY, "flags": ["-B"],
              "env": {k: v for k, v in env.items() if k != "HOME"}, "python_version": versions[0],
              "packages": versions[1] if len(versions) > 1 else "", "fold_returncodes": [], "commands": []}
    progress = os.path.join(OUT, "progress.jsonl")
    rows = []
    for split_seed, fold in FOLDS:
        cmd = [PY, "-B", FIT, "--split-seed", str(split_seed), "--fold", str(fold)]
        record["commands"].append(" ".join(cmd))
        integrity.append_progress(progress, {"event": "start", "split_seed": split_seed, "fold": fold, "t": time.time()})
        receipt = integrity.run_with_receipt(cmd, os.path.join(OUT, f"receipt-s{split_seed}-f{fold}.json.gz"),
                                             cwd=PKG, timeout=3600, env=env)
        lines = [json.loads(x) for x in receipt["stdout"].splitlines() if x.startswith("{")]
        rows += lines
        record["fold_returncodes"].append(receipt["returncode"])
        integrity.append_progress(progress, {"event": "end", "split_seed": split_seed, "fold": fold,
                                             "returncode": receipt["returncode"], "seconds": receipt["seconds"],
                                             "arms": len(lines)})
    with integrity.open_new(os.path.join(OUT, "arms.jsonl")) as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    record.update({"finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "arms": len(rows),
                   "bytecode_files_written": count_files(pycache), "cache_files_written": count_files(xdg)})
    with integrity.open_new(os.path.join(OUT, "run.json")) as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"arms": len(rows), "returncodes": record["fold_returncodes"]}))


if __name__ == "__main__":
    main()

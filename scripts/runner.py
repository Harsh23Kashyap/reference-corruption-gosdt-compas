"""Run folds under receipts. `dev` is the pre-seal development slice; `evaluate` is the sealed cohort."""
import argparse
import gzip
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
FIT = os.path.join(PKG, "scripts", "fit_fold.py")
DEV = {"out": "results/dev", "folds": [(0, 0)]}
EVALUATE = {"out": "results/evaluation", "folds": [(1, f) for f in range(5)]}


def run(plan, require_seal, pkg=PKG):
    if require_seal:
        if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
            raise SystemExit("refusing to run: no seal at results/freeze.json")
        changed = integrity.check_seal(pkg)
        if changed:
            raise SystemExit(f"refusing to run: sealed files changed: {changed}")
    out = os.path.join(pkg, plan["out"])
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite existing results in {plan['out']}")
    os.makedirs(out)
    progress = os.path.join(out, "progress.jsonl")
    rows, codes = [], []
    for split_seed, fold in plan["folds"]:
        integrity.append_progress(progress, {"event": "start", "split_seed": split_seed, "fold": fold, "t": time.time()})
        receipt = integrity.run_with_receipt(
            [PY, FIT, "--split-seed", str(split_seed), "--fold", str(fold)],
            os.path.join(out, f"receipt-s{split_seed}-f{fold}.json.gz"), cwd=pkg, timeout=3600,
            env={"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp")})
        lines = [json.loads(x) for x in receipt["stdout"].splitlines() if x.startswith("{")]
        rows += lines
        codes.append(receipt["returncode"])
        integrity.append_progress(progress, {"event": "end", "split_seed": split_seed, "fold": fold,
                                             "returncode": receipt["returncode"], "seconds": receipt["seconds"],
                                             "arms": len(lines)})
    with integrity.open_new(os.path.join(out, "arms.jsonl")) as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    return rows, codes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", choices=["dev", "evaluate"])
    a = ap.parse_args()
    rows, codes = run(DEV if a.plan == "dev" else EVALUATE, require_seal=a.plan == "evaluate")
    if a.plan == "evaluate":
        failed = any(c != 0 for c in codes)
        with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
            json.dump({"ran": True, "exit_code": 1 if failed else 0, "failure_kept": failed,
                       "fold_returncodes": codes, "arms": len(rows),
                       "outputs": ["results/evaluation/arms.jsonl", "results/evaluation/progress.jsonl"]}, f, indent=1)
    print(json.dumps({"arms": len(rows)}))


if __name__ == "__main__":
    main()

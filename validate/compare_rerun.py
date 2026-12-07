"""Compare the clean rerun (results/rerun) with the first evaluation run by the PROTOCOL.md rerun rule.

Rule: training errors, leaves, depth and the cell classification must match exactly in all 40 cells; solver
seconds may differ and are not compared. The 5 control rows are held to the same exact rule, since every cell's
class depends on its fold's control. Other deterministic fields are compared too and reported apart from the rule.

Usage: python3 validate/compare_rerun.py [--rerun-dir results/rerun] [--out results/rerun.json]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402

RULE_FIELDS = ["train_errors", "leaves", "depth"]
OTHER_FIELDS = ["status", "n_train", "n_test", "n_binary_features", "train_acc", "test_acc", "objective",
                "ref_train_error", "root_guess_bound", "objective_gap", "theorem43_bound", "bound_holds"]
TIMING_FIELDS = ["solver_seconds", "wall_seconds"]
TOP_COMMAND = ("cd ../../toolkit && python3 -m prt heavy -- "
               "/usr/bin/env PYTHONDONTWRITEBYTECODE=1 "
               "./environment/.venv/bin/python -B "
               "./scripts/rerun_clean.py")


def keyed(rows):
    return {(r.get("split_seed"), r.get("fold"), r.get("arm"), r.get("dose")): r for r in rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun-dir", default="results/rerun")
    ap.add_argument("--out", default="results/rerun.json")
    a = ap.parse_args()
    first = v.load_bundle("results/evaluation", primary=None, freeze=None)
    second = v.load_bundle(a.rerun_dir, primary=None, freeze=None)
    run_path = os.path.join(v.PKG, a.rerun_dir, "run.json")
    run = json.load(open(run_path)) if os.path.exists(run_path) else {}

    one, two = keyed(first["rows"]), keyed(second["rows"])
    differences, other = [], []
    if sorted(one, key=str) != sorted(two, key=str):
        differences.append({"field": "membership", "first_only": [list(k) for k in one if k not in two],
                            "rerun_only": [list(k) for k in two if k not in one]})
    for key in sorted(set(one) & set(two), key=str):
        for field in RULE_FIELDS:
            if one[key].get(field) != two[key].get(field):
                differences.append({"row": list(key), "field": field, "first": one[key].get(field),
                                    "rerun": two[key].get(field)})
        for field in OTHER_FIELDS:
            if one[key].get(field) != two[key].get(field):
                other.append({"row": list(key), "field": field, "first": one[key].get(field),
                              "rerun": two[key].get(field)})
    cells_one, cells_two = v.classify(first["rows"]), v.classify(second["rows"])
    for key in sorted(set(cells_one) | set(cells_two), key=str):
        a1, a2 = cells_one.get(key, {}), cells_two.get(key, {})
        if (a1.get("side"), a1.get("result")) != (a2.get("side"), a2.get("result")):
            differences.append({"cell": list(key), "field": "classification",
                                "first": [a1.get("side"), a1.get("result")], "rerun": [a2.get("side"), a2.get("result")]})
    structural = v.structural_checks(second["rows"], second["receipts"], second["progress"])
    failed_structural = [c["name"] for c in structural if not c["ok"]]
    p1, p2 = v.recompute_primary(first["rows"]), v.recompute_primary(second["rows"])
    returncodes = [second["receipts"][f].get("returncode") for f in v.FOLDS]
    matched = not differences and not failed_structural and returncodes == [0] * 5
    record = {
        "label": "clean rerun",
        "environment": ("same locked venv (environment/.venv from environment/uv.lock, no rebuild); python -B with "
                        "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX and XDG_CACHE_HOME set to new empty "
                        "directories under results/rerun/scratch, PYTHONNOUSERSITE=1, PATH=/usr/bin:/bin; seal "
                        "checked before the run"),
        "commands": [TOP_COMMAND] + run.get("commands", []),
        "run_record": os.path.relpath(run_path, v.PKG),
        "started": run.get("started"), "finished": run.get("finished"),
        "python_version": run.get("python_version"), "packages": run.get("packages"),
        "bytecode_files_written": run.get("bytecode_files_written"),
        "cache_files_written": run.get("cache_files_written"),
        "fold_returncodes": returncodes,
        "rows_compared": len(set(one) & set(two)), "cells_compared": len(set(cells_one) & set(cells_two)),
        "compared": [f"rows[*].{f}" for f in RULE_FIELDS] + ["cells[*].side", "cells[*].result", "row membership"],
        "also_compared_outside_the_rule": [f"rows[*].{f}" for f in OTHER_FIELDS],
        "excluded_fields": [f"rows[*].{f}" for f in TIMING_FIELDS],
        "tolerances": {f: "exact" for f in RULE_FIELDS + ["classification"]},
        "matched": matched,
        "differences": differences,
        "differences_outside_the_rule": other,
        "rerun_structural_checks_failed": failed_structural,
        "primary_first": {"tie_below": [p1["tie_rate_below"]["k"], p1["tie_rate_below"]["n"]],
                          "gap_above": [p1["gap_rate_above"]["k"], p1["gap_rate_above"]["n"]], "outcome": p1["outcome"]},
        "primary_rerun": {"tie_below": [p2["tie_rate_below"]["k"], p2["tie_rate_below"]["n"]],
                          "gap_above": [p2["gap_rate_above"]["k"], p2["gap_rate_above"]["n"]], "outcome": p2["outcome"]},
    }
    with open(os.path.join(v.PKG, a.out), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": matched, "differences": len(differences), "other": len(other),
                      "structural_failed": failed_structural, "returncodes": returncodes}))


if __name__ == "__main__":
    main()

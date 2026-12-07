"""Separate validator for the evaluation cohort. Reads raw outputs only and imports nothing from src/ or scripts/.

Definitions come from PROTOCOL.md: objective = errors / N + lambda * leaves with lambda = 0.001; Delta R = guessed
objective minus the fold's no-lower-bound control objective R_th; a cell is below when e(p) + lambda < R_th, above
when e(p) + lambda > R_th + 0.005, band otherwise; tie when |Delta R| <= 0.001, gap when Delta R > 0.001.
Classification uses exact fractions rebuilt from the integer counts, so float rounding cannot move a boundary cell.

Usage: python3 validate/validate_extension.py [--out results/extension-validation.json]
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
from fractions import Fraction

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAM = Fraction(1, 1000)
TIE = Fraction(1, 1000)
BAND = Fraction(5, 1000)
DOSES = [0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.3]
N_ROWS = 6907
SPLIT_SEED = 1
FOLDS = list(range(5))
DEPTH_LIMIT = 5
TARGET = 0.9
FLOOR = 8
EPS = 1e-12


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def load_bundle(run_dir="results/evaluation", primary="results/primary.json", freeze="results/freeze.json"):
    base = os.path.join(PKG, run_dir)
    with open(os.path.join(base, "arms.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    receipts = {}
    for fold in FOLDS:
        with gzip.open(os.path.join(base, f"receipt-s{SPLIT_SEED}-f{fold}.json.gz"), "rt") as f:
            receipts[fold] = json.load(f)
    with open(os.path.join(base, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    bundle = {"rows": rows, "receipts": receipts, "progress": progress, "primary": None, "freeze": None}
    if primary:
        with open(os.path.join(PKG, primary)) as f:
            bundle["primary"] = json.load(f)
    if freeze:
        with open(os.path.join(PKG, freeze)) as f:
            bundle["freeze"] = json.load(f)
    return bundle


def integer_count(rate, n):
    k = round(rate * n)
    return k if abs(rate * n - k) < 1e-6 else None


def binom_cdf(k, n, p):
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def bisect(f, lo=0.0, hi=1.0):
    """Root of a function that is negative at lo and positive at hi."""
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def clopper_pearson(k, n, alpha=0.05):
    lower = 0.0 if k == 0 else bisect(lambda p: (1 - binom_cdf(k - 1, n, p)) - alpha / 2)
    upper = 1.0 if k == n else bisect(lambda p: alpha / 2 - binom_cdf(k, n, p))
    return [lower, upper]


def classify(rows):
    """Recompute every cell from integer counts. Returns per-cell records keyed by (fold, dose)."""
    controls = {r["fold"]: r for r in rows if r.get("arm") == "th"}
    cells = {}
    for r in rows:
        if r.get("arm") != "th+lb" or r.get("dose") is None or r.get("fold") not in controls:
            continue
        c, n = controls[r["fold"]], r["n_train"]
        r_th = Fraction(c["train_errors"], n) + LAM * c["leaves"]
        r_lb = Fraction(r["train_errors"], n) + LAM * r["leaves"]
        ref_err = integer_count(r["ref_train_error"], n)
        root = Fraction(ref_err if ref_err is not None else 0, n) + LAM
        side = "below" if root < r_th else ("above" if root > r_th + BAND else "band")
        delta = r_lb - r_th
        result = "tie" if abs(delta) <= TIE else ("gap" if delta > TIE else "better_than_control")
        cells[(r["fold"], r["dose"])] = {"side": side, "result": result, "delta": delta, "r_th": r_th,
                                         "ref_errors": ref_err}
    return cells


def recompute_primary(rows):
    cells = classify(rows)
    count = {"below": 0, "below_tie": 0, "below_gap": 0, "band": 0, "above": 0, "above_gap": 0, "above_tie": 0,
             "better_than_control": 0}
    per_fold = {}
    for (fold, _), c in sorted(cells.items()):
        pf = per_fold.setdefault(fold, {"below_tie": 0, "below_gap": 0, "band": 0, "above_gap": 0, "above_tie": 0})
        count["better_than_control"] += c["result"] == "better_than_control"
        if c["side"] == "band":
            count["band"] += 1
            pf["band"] += 1
            continue
        count[c["side"]] += 1
        key = f"{c['side']}_{c['result']}"
        if key in count:
            count[key] += 1
            pf[key] += 1
    below, above = count["below"], count["above"]
    tie_k, gap_k = count["below_tie"], count["above_gap"]
    floor_met = below >= FLOOR and above >= FLOOR
    tie_rate = tie_k / below if below else None
    gap_rate = gap_k / above if above else None
    dose0 = [r for r in rows if r.get("arm") == "th+lb" and r.get("dose") == 0.0]
    tied0 = sum(cells[(r["fold"], 0.0)]["result"] == "tie" for r in dose0 if (r["fold"], 0.0) in cells)
    controls = {r["fold"]: r for r in rows if r.get("arm") == "th"}
    return {
        "cells": cells, "counts": count, "per_fold": per_fold,
        "tie_rate_below": {"k": tie_k, "n": below, "rate": tie_rate,
                           "ci95": clopper_pearson(tie_k, below) if below else None},
        "gap_rate_above": {"k": gap_k, "n": above, "rate": gap_rate,
                           "ci95": clopper_pearson(gap_k, above) if above else None},
        "floor_met": floor_met,
        "target_met": bool(floor_met and tie_rate >= TARGET and gap_rate >= TARGET),
        "outcome": {
            "A_root_rule_holds": bool(floor_met and tie_rate >= TARGET and gap_rate >= TARGET),
            "B_early_gaps": bool(floor_met and count["below_gap"] / below > 0.10),
            "C_late_or_absent_gaps": bool(floor_met and count["above_tie"] / above > 0.10),
            "inconclusive": not floor_met,
        },
        "dose0": {"tied_folds": tied0, "folds": len(dose0), "reproduced": tied0 >= 4,
                  "discordant_folds": len(dose0) - tied0,
                  "train_acc_mean": sum(r["train_acc"] for r in dose0) / len(dose0) if dose0 else None,
                  "test_acc_mean": sum(r["test_acc"] for r in dose0) / len(dose0) if dose0 else None},
        "violations": [{"fold": r["fold"], "dose": r["dose"]} for r in rows
                       if r.get("arm") == "th+lb" and r.get("dose") is not None
                       and r["objective"] > r["theorem43_bound"] + EPS],
        "non_converged": [{"fold": r["fold"], "arm": r["arm"], "dose": r["dose"], "status": r["status"]}
                          for r in rows if r.get("status") != "Status.CONVERGED"],
        "control_objectives": {f: Fraction(c["train_errors"], c["n_train"]) + LAM * c["leaves"]
                               for f, c in controls.items()},
    }


def check(name, ok, detail=""):
    return {"name": name, "ok": bool(ok), "detail": detail}


def structural_checks(rows, receipts, progress):
    out = []
    expected = []
    for f in FOLDS:
        expected.append((f, "th", None))
        expected += [(f, "th+lb", d) for d in DOSES]
    keys = [(r.get("fold"), r.get("arm"), r.get("dose")) for r in rows]
    out.append(check("row count", len(rows) == 45, f"{len(rows)} rows, protocol expects 5 folds x (1 control + 8 doses) = 45"))
    out.append(check("membership: every fold has one control and the 8 protocol doses, no extras or duplicates",
                     sorted(keys, key=str) == sorted(expected, key=str) and len(set(keys)) == len(keys),
                     f"{len(set(keys))} distinct (fold, arm, dose) keys of {len(keys)}"))
    out.append(check("order: fold-major, control first, doses ascending", keys == expected))
    out.append(check("split seed is 1 in every row", all(r.get("split_seed") == SPLIT_SEED for r in rows)))

    receipt_rows, bad = [], []
    for fold in FOLDS:
        rec = receipts[fold]
        if rec.get("returncode") != 0 or rec.get("timed_out"):
            bad.append(f"fold {fold}: returncode {rec.get('returncode')}, timed_out {rec.get('timed_out')}")
        cmd = rec.get("cmd", [])
        if cmd[-4:] != ["--split-seed", str(SPLIT_SEED), "--fold", str(fold)]:
            bad.append(f"fold {fold}: receipt command {cmd[-4:]}")
        receipt_rows += [json.loads(x) for x in rec.get("stdout", "").splitlines() if x.startswith("{")]
    out.append(check("receipts: 5 of 5 folds exited 0, no timeout, command names the fold", not bad, "; ".join(bad)))
    out.append(check("arms.jsonl equals the receipt stdout rows, same order", receipt_rows == rows,
                     f"{len(receipt_rows)} receipt rows against {len(rows)} arms rows"))
    ends = {p["fold"]: p for p in progress if p.get("event") == "end"}
    per_fold_rows = {f: sum(1 for r in rows if r.get("fold") == f) for f in FOLDS}
    out.append(check("progress.jsonl: one end event per fold, return code 0, arm count matches",
                     sorted(ends) == FOLDS and all(ends[f]["returncode"] == 0 and ends[f]["arms"] == per_fold_rows[f]
                                                   for f in FOLDS),
                     json.dumps(per_fold_rows)))

    split_bad, n_test_total = [], 0
    for f in FOLDS:
        fr = [r for r in rows if r.get("fold") == f]
        sizes = {(r["n_train"], r["n_test"], r["n_binary_features"]) for r in fr}
        if len(sizes) != 1:
            split_bad.append(f"fold {f}: {sorted(sizes)}")
            continue
        n_train, n_test, _ = sizes.pop()
        n_test_total += n_test
        if n_train + n_test != N_ROWS or n_train not in (5525, 5526):
            split_bad.append(f"fold {f}: {n_train} + {n_test}")
    out.append(check("splits: each fold has one N, N + test = 6907, N in {5525, 5526}, test folds cover 6907 rows once",
                     not split_bad and n_test_total == N_ROWS, "; ".join(split_bad) or f"test rows total {n_test_total}"))

    def ident(name, bad_rows):
        out.append(check(name, not bad_rows, "; ".join(bad_rows[:5])))

    ident("objective = errors / N + 0.001 x leaves in every row",
          [f"{k}" for r, k in zip(rows, keys) if abs(r["objective"] - (r["train_errors"] / r["n_train"] + 0.001 * r["leaves"])) > EPS])
    ident("train accuracy = 1 - errors / N in every row",
          [f"{k}" for r, k in zip(rows, keys) if abs(r["train_acc"] - (1 - r["train_errors"] / r["n_train"])) > EPS])
    ident("test accuracy is a whole count over the test fold",
          [f"{k}" for r, k in zip(rows, keys) if integer_count(r["test_acc"], r["n_test"]) is None])
    ident("leaves >= 1, 0 <= depth <= 5, leaves <= 2^depth",
          [f"{k}" for r, k in zip(rows, keys) if not (r["leaves"] >= 1 and 0 <= r["depth"] <= DEPTH_LIMIT and r["leaves"] <= 2 ** r["depth"])])
    ident("status is CONVERGED or NON_CONVERGENCE",
          [f"{k}" for r, k in zip(rows, keys) if r.get("status") not in ("Status.CONVERGED", "Status.NON_CONVERGENCE")])

    controls = {r["fold"]: r for r in rows if r.get("arm") == "th"}
    dosed = [(r, k) for r, k in zip(rows, keys)
             if r.get("arm") == "th+lb" and r.get("dose") is not None and r.get("fold") in controls]
    ident("objective_gap = guessed objective - control objective",
          [f"{k}" for r, k in dosed if abs(r["objective_gap"] - (r["objective"] - controls[r["fold"]]["objective"])) > EPS])
    ident("root_guess_bound = reference error + 0.001",
          [f"{k}" for r, k in dosed if abs(r["root_guess_bound"] - (r["ref_train_error"] + 0.001)) > EPS])
    ident("reference error is a whole count over N",
          [f"{k}" for r, k in dosed if integer_count(r["ref_train_error"], r["n_train"]) is None])
    ident("bound_holds agrees with objective <= theorem43_bound",
          [f"{k}" for r, k in dosed if r["bound_holds"] != (r["objective"] <= r["theorem43_bound"] + EPS)])

    slack_bad = []
    for r, k in dosed:
        c, n = controls[r["fold"]], r["n_train"]
        m = integer_count(r["theorem43_bound"] - r["ref_train_error"] - 0.001 * c["leaves"], n)
        if m is None or not 0 <= m <= c["train_errors"]:
            slack_bad.append(f"{k}: {m}")
    ident("Theorem 4.3 bound = reference error + (m control errors) / N + 0.001 x control leaves, 0 <= m <= control errors",
          slack_bad)

    nest_bad = []
    for f in FOLDS:
        fr = {r["dose"]: r for r in rows if r.get("fold") == f and r.get("arm") == "th+lb" and r.get("dose") is not None}
        if 0.0 not in fr:
            nest_bad.append(f"fold {f}: no dose 0")
            continue
        n = fr[0.0]["n_train"]
        k0 = integer_count(fr[0.0]["ref_train_error"], n)
        prev = k0
        for d in sorted(fr):
            k = integer_count(fr[d]["ref_train_error"], n)
            if k is None or k0 is None or k < prev or abs((k - k0) - d * (n - k0)) > 0.5 + 1e-9:
                nest_bad.append(f"fold {f} dose {d}: {k}")
            prev = k if k is not None else prev
    ident("nested corruption: reference errors rise by round(p x correct count) and never fall", nest_bad)
    return out


def primary_checks(rows, primary):
    out = []
    rec = recompute_primary(rows)
    cnt, pc = rec["counts"], primary.get("counts", {})
    keys = ["below", "below_tie", "below_gap", "band", "above", "above_gap", "above_tie"]
    out.append(check("counts: below, band and above cells and their ties and gaps",
                     all(cnt[k] == pc.get(k) for k in keys),
                     "recomputed " + json.dumps({k: cnt[k] for k in keys})))
    pp = primary.get("primary", {})
    for name, key in (("tie rate among below cells", "tie_rate_below"), ("gap rate among above cells", "gap_rate_above")):
        mine, theirs = rec[key], pp.get(key, {})
        ok = (mine["k"] == theirs.get("k") and mine["n"] == theirs.get("n")
              and mine["rate"] is not None and abs(mine["rate"] - theirs.get("rate", -1)) <= EPS
              and all(abs(a - b) <= 1e-9 for a, b in zip(mine["ci95"], theirs.get("ci95_clopper_pearson", [9, 9]))))
        out.append(check(f"primary endpoint: {name} and Clopper-Pearson 95 percent interval", ok,
                         f"{mine['k']} of {mine['n']} = {mine['rate']:.4f}, interval {mine['ci95'][0]:.4f} to {mine['ci95'][1]:.4f}"))
    out.append(check("precision floor and numerical target",
                     rec["floor_met"] == pp.get("precision_floor_met") and rec["target_met"] == pp.get("target_met")
                     and pp.get("target") == TARGET and pp.get("precision_floor") == FLOOR,
                     f"floor met {rec['floor_met']}, target met {rec['target_met']}"))
    out.append(check("outcome flags A, B, C and inconclusive", rec["outcome"] == primary.get("outcome"),
                     json.dumps(rec["outcome"])))
    d0, pd0 = rec["dose0"], primary.get("dose0_paper_ordering", {})
    out.append(check("dose-0 paper ordering: tied folds, discordant folds, mean train and test accuracy",
                     all(d0[k] == pd0.get(k) for k in ("tied_folds", "folds", "reproduced", "discordant_folds"))
                     and abs(d0["train_acc_mean"] - pd0.get("train_acc_mean", -1)) <= EPS
                     and abs(d0["test_acc_mean"] - pd0.get("test_acc_mean", -1)) <= EPS,
                     f"{d0['tied_folds']} of {d0['folds']} tied, train {d0['train_acc_mean']:.4f}, test {d0['test_acc_mean']:.4f}"))
    out.append(check("Theorem 4.3 violations", rec["violations"] == primary.get("theorem43_violations"),
                     f"{len(rec['violations'])} violations in 40 cells"))
    out.append(check("non-converged fits", rec["non_converged"] == primary.get("non_converged_fits"),
                     f"{len(rec['non_converged'])} non-converged fits"))
    pf_bad = []
    for f in FOLDS:
        theirs = primary.get("per_fold", {}).get(str(f), {})
        mine = rec["per_fold"].get(f, {})
        if any(mine.get(k) != theirs.get(k) for k in ("below_tie", "below_gap", "band", "above_gap", "above_tie")):
            pf_bad.append(f"fold {f}")
        if abs(float(rec["control_objectives"].get(f, -1)) - theirs.get("control_objective", -2)) > EPS:
            pf_bad.append(f"fold {f} control objective")
    out.append(check("per-fold counts and control objectives", not pf_bad, "; ".join(pf_bad)))
    cell_bad = []
    listed = {(c["fold"], c["dose"]): c for c in primary.get("cell_rows", [])}
    for key, c in rec["cells"].items():
        theirs = listed.get(key)
        if (theirs is None or theirs.get("side") != c["side"] or theirs.get("result") != c["result"]
                or abs(theirs.get("delta_R", 9) - float(c["delta"])) > 1e-9
                or theirs.get("ref_train_errors") != c["ref_errors"]):
            cell_bad.append(f"fold {key[0]} dose {key[1]}")
    out.append(check("cell rows: side, result, delta R and reference errors for all 40 cells",
                     not cell_bad and len(listed) == len(rec["cells"]) == 40, "; ".join(cell_bad[:5])))
    out.append(check("arms, cells and folds used", primary.get("arms") == len(rows) and primary.get("cells") == len(rec["cells"])
                     and primary.get("folds_used") == sorted(rec["control_objectives"]) and primary.get("folds_dropped") == [],
                     f"{len(rows)} arms, {len(rec['cells'])} cells"))
    return out, rec


def seal_check(freeze):
    bad = [rel for rel, digest in freeze.get("files", {}).items()
           if not os.path.exists(os.path.join(PKG, rel)) or sha256(os.path.join(PKG, rel)) != digest]
    return [check("seal: sealed files match results/freeze.json", not bad and len(freeze.get("files", {})) == 7,
                  f"{len(freeze.get('files', {})) - len(bad)} of {len(freeze.get('files', {}))} match" + (f"; changed {bad}" if bad else ""))]


def run_checks(bundle):
    out = structural_checks(bundle["rows"], bundle["receipts"], bundle["progress"])
    rec = None
    if bundle.get("primary") is not None:
        more, rec = primary_checks(bundle["rows"], bundle["primary"])
        out += more
    if bundle.get("freeze") is not None:
        out += seal_check(bundle["freeze"])
    return out, rec


def rederive(row, control_objective):
    row["objective"] = row["train_errors"] / row["n_train"] + 0.001 * row["leaves"]
    row["train_acc"] = 1 - row["train_errors"] / row["n_train"]
    row["objective_gap"] = row["objective"] - control_objective
    row["bound_holds"] = bool(row["objective"] <= row["theorem43_bound"] + EPS)


def rewrite_receipts(b):
    for fold in FOLDS:
        b["receipts"][fold]["stdout"] = "".join(json.dumps(r) + "\n" for r in b["rows"] if r.get("fold") == fold)


def find(rows, fold, dose):
    return next(i for i, r in enumerate(rows) if r["fold"] == fold and r["dose"] == dose)


def corruptions():
    def swap_rows(b):
        i, j = find(b["rows"], 2, 0.03), find(b["rows"], 2, 0.1)
        b["rows"][i], b["rows"][j] = b["rows"][j], b["rows"][i]

    def swap_rows_and_receipts(b):
        swap_rows(b)
        for fold in FOLDS:
            b["receipts"][fold]["stdout"] = "".join(json.dumps(r) + "\n" for r in b["rows"] if r["fold"] == fold)

    def score_bump(b):
        b["rows"][find(b["rows"], 3, 0.05)]["train_errors"] += 1

    def score_consistent(b):
        rows = b["rows"]
        i = find(rows, 0, 0.03)
        control = rows[find(rows, 0, None)]
        rows[i]["train_errors"] = control["train_errors"] + 3
        rows[i]["leaves"] = control["leaves"]
        rederive(rows[i], control["objective"])
        rewrite_receipts(b)

    def drop_cell(b):
        del b["rows"][find(b["rows"], 3, 0.05)]
        rewrite_receipts(b)

    def move_cell(b):
        b["rows"][find(b["rows"], 4, 0.1)]["fold"] = 3

    def test_membership(b):
        for r in b["rows"]:
            if r["fold"] == 2:
                r["n_test"] += 1
                r["n_train"] -= 1

    def flip_bound(b):
        r = b["rows"][find(b["rows"], 0, 0.3)]
        r["bound_holds"] = not r["bound_holds"]

    def flip_arm(b):
        b["rows"][find(b["rows"], 2, None)]["arm"] = "th+lb"

    def flip_outcome(b):
        b["primary"]["outcome"]["C_late_or_absent_gaps"] = True

    def flip_cell_label(b):
        cell = next(c for c in b["primary"]["cell_rows"] if c["fold"] == 1 and c["dose"] == 0.02)
        cell["result"] = "gap"

    def seal_digest(b):
        first = sorted(b["freeze"]["files"])[0]
        b["freeze"]["files"][first] = "0" * 64

    return [
        ("reorder: swap two dosed rows in fold 2 (arms.jsonl only)", swap_rows),
        ("reorder: swap two dosed rows in fold 2 and rewrite the receipts to match", swap_rows_and_receipts),
        ("score change: fold 3 dose 0.05 training errors +1, other fields untouched", score_bump),
        ("score change: fold 0 dose 0.03 set to control leaves and control errors + 3 with every derived field "
         "and the receipts rewritten (a gap becomes a tie)", score_consistent),
        ("membership change: drop the fold 3 dose 0.05 cell and rewrite the receipts", drop_cell),
        ("membership change: relabel the fold 4 dose 0.1 row as fold 3", move_cell),
        ("membership change: move one row from the fold 2 training set to its test set", test_membership),
        ("label flip: bound_holds on fold 0 dose 0.3", flip_bound),
        ("label flip: fold 2 control labelled th+lb", flip_arm),
        ("label flip: outcome C set true in primary.json", flip_outcome),
        ("label flip: fold 1 dose 0.02 cell result tie to gap in primary.json", flip_cell_label),
        ("hash change: one sealed-file digest altered in the freeze record", seal_digest),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/extension-validation.json")
    a = ap.parse_args()
    inputs = ["results/evaluation/arms.jsonl", "results/evaluation/progress.jsonl"]
    inputs += [f"results/evaluation/receipt-s{SPLIT_SEED}-f{f}.json.gz" for f in FOLDS]
    inputs += ["results/primary.json", "results/freeze.json", "PROTOCOL.md"]
    bundle = load_bundle()
    checks, rec = run_checks(bundle)
    tests = []
    for name, corrupt in corruptions():
        b = copy.deepcopy(bundle)
        corrupt(b)
        try:
            failed = [c["name"] for c in run_checks(b)[0] if not c["ok"]]
        except (KeyError, TypeError, ValueError, ZeroDivisionError, StopIteration) as exc:
            failed = [f"validator refused the input: {type(exc).__name__}: {exc}"]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    passed = all(c["ok"] for c in checks)
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {p: sha256(os.path.join(PKG, p)) for p in inputs},
        "passed": passed,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": {
                "tie_rate_below": {"k": rec["tie_rate_below"]["k"], "n": rec["tie_rate_below"]["n"],
                                   "rate": rec["tie_rate_below"]["rate"], "ci95": rec["tie_rate_below"]["ci95"]},
                "gap_rate_above": {"k": rec["gap_rate_above"]["k"], "n": rec["gap_rate_above"]["n"],
                                   "rate": rec["gap_rate_above"]["rate"], "ci95": rec["gap_rate_above"]["ci95"]},
            },
            "counts": rec["counts"],
            "outcome": rec["outcome"],
            "dose0_paper_ordering": rec["dose0"],
            "theorem43_violations": len(rec["violations"]),
            "non_converged_fits": len(rec["non_converged"]),
        },
        "not_checked": [
            "Theorem 4.3 bound from raw labels: per-row predictions are not stored (PROTOCOL.md, Validation scope)",
            "primary.json counts.below_control: not defined in PROTOCOL.md; recomputed cells with Delta R < -0.001 are "
            "reported as counts.better_than_control",
            "solver and wall seconds: timings, not compared",
        ],
    }
    with open(os.path.join(PKG, a.out), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "checks": len(checks), "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests)}))


if __name__ == "__main__":
    main()

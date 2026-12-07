"""Primary endpoint and secondary measures from the evaluation arms, as PROTOCOL.md defines them."""
import argparse
import json
import os
import sys
from fractions import Fraction

from scipy.stats import beta

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

LAMBDA = Fraction(1, 1000)
TIE_MARGIN = Fraction(1, 1000)
BAND = Fraction(5, 1000)
CONVERGED = "Status.CONVERGED"
TARGET = 0.90
OUTCOME_SHARE = 0.10
FLOOR = 8
TABLE6 = {"train_acc": 0.688, "test_acc": 0.681}


def clopper_pearson(k, n, alpha=0.05):
    if n == 0:
        return None
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
    return [lo, hi]


def rate(k, n):
    return {"k": k, "n": n, "rate": k / n if n else None, "ci95_clopper_pearson": clopper_pearson(k, n)}


def objective(errors, n, leaves):
    return Fraction(errors, n) + LAMBDA * leaves


def cells_of(rows):
    """Exact rational arithmetic, so a one-leaf difference of exactly 0.001 counts as a tie."""
    controls = {r["fold"]: r for r in rows if r["arm"] == "th"}
    cells, dropped, problems = [], [], []
    for fold in sorted({r["fold"] for r in rows}):
        th = controls.get(fold)
        if th is None or th["status"] != CONVERGED:
            dropped.append({"fold": fold, "control_status": None if th is None else th["status"]})
            continue
        n = th["n_train"]
        r_th = objective(th["train_errors"], n, th["leaves"])
        for r in sorted((x for x in rows if x["fold"] == fold and x["arm"] == "th+lb"), key=lambda x: x["dose"]):
            ref_wrong = round(r["ref_train_error"] * n)
            if abs(ref_wrong / n - r["ref_train_error"]) > 1e-9:
                problems.append(f"fold {fold} dose {r['dose']}: ref_train_error is not a count over n_train")
            root = Fraction(ref_wrong, n) + LAMBDA
            gap = objective(r["train_errors"], n, r["leaves"]) - r_th
            side = "below" if root < r_th else "above" if root > r_th + BAND else "band"
            result = "tie" if abs(gap) <= TIE_MARGIN else "gap" if gap > 0 else "below_control"
            slack = r["theorem43_bound"] - float(r_th)
            cells.append({
                "fold": fold, "dose": r["dose"], "side": side, "result": result,
                "ref_train_errors": ref_wrong, "n_train": n, "root_guess_bound": float(root),
                "control_objective": float(r_th), "delta_R": float(gap),
                "theorem43_bound": r["theorem43_bound"], "bound_holds": r["bound_holds"],
                "slack_share": float(gap) / slack if side == "above" and slack > 0 else None,
                "status": r["status"], "train_errors": r["train_errors"], "leaves": r["leaves"], "depth": r["depth"],
                "train_acc": r["train_acc"], "test_acc": r["test_acc"], "solver_seconds": r["solver_seconds"],
            })
    return cells, dropped, problems


def summarize(rows):
    cells, dropped, problems = cells_of(rows)
    below = [c for c in cells if c["side"] == "below"]
    above = [c for c in cells if c["side"] == "above"]
    band = [c for c in cells if c["side"] == "band"]
    count = lambda cs, res: sum(c["result"] == res for c in cs)  # noqa: E731
    tie_below, gap_below = count(below, "tie"), count(below, "gap")
    gap_above, tie_above = count(above, "gap"), count(above, "tie")
    floor_met = len(below) >= FLOOR and len(above) >= FLOOR
    outcome = {
        "A_root_rule_holds": floor_met and tie_below >= TARGET * len(below) and gap_above >= TARGET * len(above),
        "B_early_gaps": floor_met and gap_below > OUTCOME_SHARE * len(below),
        "C_late_or_absent_gaps": floor_met and tie_above > OUTCOME_SHARE * len(above),
        "inconclusive": not floor_met,
    }
    used = sorted({c["fold"] for c in cells})
    dose0 = [c for c in cells if c["dose"] == 0.0]
    dose0_ties = count(dose0, "tie")
    per_fold = {}
    for fold in used:
        fc = [c for c in cells if c["fold"] == fold]
        per_fold[str(fold)] = {
            "control_objective": fc[0]["control_objective"],
            "below_tie": count([c for c in fc if c["side"] == "below"], "tie"),
            "below_gap": count([c for c in fc if c["side"] == "below"], "gap"),
            "band": sum(c["side"] == "band" for c in fc),
            "above_gap": count([c for c in fc if c["side"] == "above"], "gap"),
            "above_tie": count([c for c in fc if c["side"] == "above"], "tie"),
        }
    controls = [r for r in rows if r["arm"] == "th"]
    return {
        "arms": len(rows), "cells": len(cells), "folds_used": used, "folds_dropped": dropped,
        "counts": {"below": len(below), "below_tie": tie_below, "below_gap": gap_below, "band": len(band),
                   "above": len(above), "above_gap": gap_above, "above_tie": tie_above,
                   "below_control": count(cells, "below_control")},
        "primary": {"tie_rate_below": rate(tie_below, len(below)), "gap_rate_above": rate(gap_above, len(above)),
                    "target": TARGET, "precision_floor": FLOOR, "precision_floor_met": floor_met,
                    "target_met": outcome["A_root_rule_holds"]},
        "outcome": outcome,
        "dose0_paper_ordering": {
            "tied_folds": dose0_ties, "folds": len(dose0), "reproduced": dose0_ties >= 4,
            "discordant_folds": len(dose0) - dose0_ties,
            "train_acc_mean": sum(c["train_acc"] for c in dose0) / len(dose0) if dose0 else None,
            "test_acc_mean": sum(c["test_acc"] for c in dose0) / len(dose0) if dose0 else None,
            "table6": TABLE6,
        },
        "theorem43_violations": [c for c in cells if not c["bound_holds"]],
        "non_converged_fits": [{"fold": r["fold"], "arm": r["arm"], "dose": r["dose"], "status": r["status"]}
                               for r in rows if r["status"] != CONVERGED],
        "solver_seconds": {"control": [r["solver_seconds"] for r in controls],
                           "dosed_total": sum(c["solver_seconds"] for c in cells)},
        "per_fold": per_fold, "problems": problems, "cell_rows": cells,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default=os.path.join(PKG, "results", "evaluation", "arms.jsonl"))
    ap.add_argument("--out", default=os.path.join(PKG, "results", "primary.json"))
    a = ap.parse_args()
    with open(a.arms) as f:
        rows = [json.loads(x) for x in f if x.strip()]
    result = {"source": os.path.relpath(a.arms, PKG), **summarize(rows)}
    with integrity.open_new(a.out) as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    print(json.dumps({k: result[k] for k in ("counts", "primary", "outcome", "dose0_paper_ordering")}, indent=1))


if __name__ == "__main__":
    main()

"""Fit every arm on one fold and print one JSON line per arm. Called by the runners under a receipt."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import core  # noqa: E402

DOSES = (0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split-seed", type=int, required=True)
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--doses", type=float, nargs="+", default=list(DOSES))
    args = ap.parse_args()

    X, y = core.load()
    train_idx, test_idx = core.folds(len(y), args.split_seed)[args.fold]
    X_tr, X_te, y_tr, y_te = X.iloc[train_idx], X.iloc[test_idx], y[train_idx], y[test_idx]
    Xb_tr, Xb_te = core.binarize(X_tr, y_tr, X_te)
    y_ref = core.reference_labels(Xb_tr, y_tr)
    tag = {"split_seed": args.split_seed, "fold": args.fold, "n_binary_features": int(Xb_tr.shape[1])}

    clf, wall = core.fit(Xb_tr, y_tr)
    th = core.summarize(clf, wall, Xb_tr, y_tr, Xb_te, y_te)
    th_pred = th.pop("train_pred")
    print(json.dumps({**tag, "arm": "th", "dose": None, **th}), flush=True)

    for dose in args.doses:
        ref = core.corrupt(y_ref, y_tr, dose, seed=1000 * args.split_seed + args.fold)
        clf, wall = core.fit(Xb_tr, y_tr, y_ref=ref)
        lb = core.summarize(clf, wall, Xb_tr, y_tr, Xb_te, y_te)
        lb.pop("train_pred")
        bound = core.theorem43_bound(ref, y_tr, th_pred, th["leaves"])
        print(json.dumps({**tag, "arm": "th+lb", "dose": dose,
                          "ref_train_error": float((ref != y_tr).mean()),
                          "root_guess_bound": float((ref != y_tr).mean()) + core.LAMBDA,
                          "objective_gap": lb["objective"] - th["objective"],
                          "theorem43_bound": bound, "bound_holds": bool(lb["objective"] <= bound + 1e-12),
                          **lb}), flush=True)


if __name__ == "__main__":
    main()

"""Shared pieces for the COMPAS reference-ensemble study: folds, guessing, fits and the Theorem 4.3 bound."""
import hashlib
import os
import time

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import KFold

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
DATA = os.path.join(ROOT, "cache", "repos", "gosdt-guesses", "datasets", "compas.csv")
DATA_SHA256 = "ad622044b3aedb8bcd238d6e1c702b11a69c743b843d80e1373f3064a173e04a"

LAMBDA = 0.001
DEPTH_BUDGET = 5
GBDT_N_EST = 20
GBDT_MAX_DEPTH = 3
GBDT_LR = 0.1
GBDT_SEED = 0
TIME_LIMIT = 600


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def load(path=DATA, expected=DATA_SHA256):
    digest = sha256(path)
    if digest != expected:
        raise RuntimeError(f"dataset hash {digest} does not match the pinned {expected}")
    df = pd.read_csv(path)
    return df.iloc[:, :-1], df.iloc[:, -1].to_numpy()


def folds(n_rows, split_seed, n_splits=5):
    return list(KFold(n_splits=n_splits, shuffle=True, random_state=split_seed).split(np.arange(n_rows)))


def binarize(X_train, y_train, X_test):
    from gosdt import ThresholdGuessBinarizer
    enc = ThresholdGuessBinarizer(n_estimators=GBDT_N_EST, max_depth=GBDT_MAX_DEPTH,
                                  learning_rate=GBDT_LR, random_state=GBDT_SEED)
    enc.set_output(transform="pandas")
    return enc.fit_transform(X_train, y_train), enc.transform(X_test)


def reference_labels(Xb_train, y_train):
    ref = GradientBoostingClassifier(n_estimators=GBDT_N_EST, max_depth=GBDT_MAX_DEPTH,
                                     learning_rate=GBDT_LR, random_state=GBDT_SEED)
    ref.fit(Xb_train, y_train)
    return ref.predict(Xb_train)


def corrupt(y_ref, y_true, fraction, seed):
    """Flip the reference label on a random `fraction` of the points the reference gets right.

    One permutation per seed, so a larger fraction flips a superset of the points a smaller one flips.
    """
    y_ref = np.asarray(y_ref).copy()
    right = np.flatnonzero(y_ref == np.asarray(y_true))
    k = int(round(fraction * right.size))
    if k:
        pick = np.random.default_rng(seed).permutation(right)[:k]
        y_ref[pick] = 1 - y_ref[pick]
    return y_ref


def tree_shape(node):
    """(leaves, depth) with a root-only tree at depth 0, the wrapper's convention."""
    if not hasattr(node, "left_child"):
        return 1, 0
    ll, ld = tree_shape(node.left_child)
    rl, rd = tree_shape(node.right_child)
    return ll + rl, 1 + max(ld, rd)


def objective(errors, n, leaves, lam=LAMBDA):
    return errors / n + lam * leaves


def fit(Xb_train, y_train, y_ref=None, time_limit=TIME_LIMIT):
    from gosdt import GOSDTClassifier
    clf = GOSDTClassifier(regularization=LAMBDA, depth_budget=DEPTH_BUDGET, time_limit=time_limit,
                          worker_limit=1, verbose=False)
    started = time.perf_counter()
    clf.fit(Xb_train, y_train, y_ref=y_ref)
    wall = time.perf_counter() - started
    return clf, wall


def summarize(clf, wall, Xb_train, y_train, Xb_test, y_test):
    leaves, depth = tree_shape(clf.trees_[0].tree)
    pred = clf.predict(Xb_train)
    errors = int(np.sum(pred != y_train))
    n = len(y_train)
    return {
        "status": str(clf.result_.status), "solver_seconds": float(clf.result_.time), "wall_seconds": round(wall, 3),
        "train_errors": errors, "n_train": n, "train_acc": 1 - errors / n,
        "test_acc": float(np.mean(clf.predict(Xb_test) == y_test)), "n_test": len(y_test),
        "leaves": leaves, "depth": depth, "objective": objective(errors, n, leaves),
        "train_pred": pred,
    }


def theorem43_bound(y_ref, y_train, pred_t, leaves_t, lam=LAMBDA):
    """Right side of Theorem 4.3 for a comparison tree t under the same depth limit."""
    y_ref, y_train, pred_t = map(np.asarray, (y_ref, y_train, pred_t))
    n = len(y_train)
    ref_wrong = int(np.sum(y_ref != y_train))
    t_wrong_where_ref_right = int(np.sum((y_ref == y_train) & (pred_t != y_train)))
    return ref_wrong / n + t_wrong_where_ref_right / n + lam * leaves_t

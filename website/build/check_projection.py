"""Compare every field in dist/data.json back to claims.json and results/, re-derive each cell's class from integer
counts, and check that every claim sentence on the built page is the claims.json text word for word. Exit 1 on any
difference."""
import hashlib
import html
import json
import os
import re
import sys
from fractions import Fraction

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist")
sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402


def classify(cell, control, rule):
    lam = Fraction(rule["lambda"]).limit_denominator(10 ** 6)
    tie = Fraction(rule["tie_margin"]).limit_denominator(10 ** 6)
    band = Fraction(rule["band"]).limit_denominator(10 ** 6)
    n = control["n_train"]
    root = Fraction(cell["ref_train_errors"], n) + lam
    r_th = Fraction(control["train_errors"], n) + lam * control["leaves"]
    gap = Fraction(cell["train_errors"] - control["train_errors"], n) + lam * (cell["leaves"] - control["leaves"])
    side = "below" if root < r_th else "above" if root > r_th + band else "band"
    result = "tie" if abs(gap) <= tie else "gap" if gap > 0 else "below_control"
    return side, result, float(root), float(r_th), float(gap)


def main():
    problems = []
    data = json.load(open(os.path.join(DIST, "data.json")))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")

    expected = project_data.build()
    for key in sorted(set(expected) | set(data)):
        if expected.get(key) != data.get(key):
            problems.append(f"field {key} differs from a fresh projection of claims.json and results/")

    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src or any(src[k] != c[k] for k in project_data.CLAIM_FIELDS):
            problems.append(f"claim {c['id']} differs from claims.json")

    controls = {c["fold"]: c for c in data["controls"]}
    for cell in data["cells"]:
        side, result, root, r_th, gap = classify(cell, controls[cell["fold"]], data["rule"])
        where = f"fold {cell['fold']} dose {cell['dose']}"
        if (side, result) != (cell["side"], cell["result"]):
            problems.append(f"{where}: recorded {cell['side']}/{cell['result']}, re-derived {side}/{result}")
        for name, mine in (("root_guess_bound", root), ("control_objective", r_th), ("delta_R", gap)):
            if abs(mine - cell[name]) > 1e-12:
                problems.append(f"{where}: {name} does not follow from the integer counts")

    page = open(os.path.join(DIST, "index.html"), encoding="utf-8").read()
    shown = re.findall(r'<(\w+)[^>]*\bdata-claim="(C\d+)"[^>]*>(.*?)</\1>', page, re.S)
    for _, cid, inner in shown:
        text = " ".join(html.unescape(re.sub(r"<[^>]+>", "", inner)).split())
        if cid not in claims:
            problems.append(f"page shows unknown claim {cid}")
        elif text != claims[cid]["text"]:
            problems.append(f"page text for {cid} is not the claims.json sentence")

    for p in problems:
        print("FAIL", p)
    print(f"projection check: {len(data['cells'])} cells, {len(data['controls'])} controls, {len(data['claims'])} claims, "
          f"{len(shown)} claim sentences on the page:", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

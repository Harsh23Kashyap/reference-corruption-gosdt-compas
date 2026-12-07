"""Check a case exported from the run ledger.

Usage: python3 website/tools/check_export.py <export.json> [data.json]

Accepts the file only if its provenance matches the bundled data.json (package version, data sha256, known claim
ids), the exported cell and its control equal the recorded rows, and the cell's side, result and the rule's verdict
re-derive from the integer counts with exact fractions."""
import hashlib
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def frac(x):
    return Fraction(x).limit_denominator(10 ** 6)


def check(export, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("the bundled data.json does not match its own sha256")
    if export.get("schema") != 1:
        problems.append("schema is not 1")
    if export.get("package_version") != data.get("package_version"):
        problems.append("package_version differs from data.json")
    if export.get("data_sha256") != data.get("data_sha256"):
        problems.append("data_sha256 differs from data.json")
    known = {c["id"] for c in data.get("claims", [])}
    ids = export.get("claim_ids") or []
    if not ids or any(i not in known for i in ids):
        problems.append(f"claim_ids {ids} are empty or not in data.json")

    case = export.get("case") or {}
    cell = next((c for c in data["cells"] if c["fold"] == case.get("fold") and c["dose"] == case.get("dose")), None)
    if cell is None:
        return problems + [f"no recorded cell for fold {case.get('fold')} dose {case.get('dose')}"]
    if case != cell:
        problems.append("case fields differ from the recorded cell")
    control = next(c for c in data["controls"] if c["fold"] == cell["fold"])
    if export.get("control") != control:
        problems.append("control fields differ from the recorded control for this fold")
    if export.get("rule") != data.get("rule"):
        problems.append("rule differs from data.json")

    rule = data["rule"]
    n = control["n_train"]
    lam = frac(rule["lambda"])
    root = Fraction(cell["ref_train_errors"], n) + lam
    r_th = Fraction(control["train_errors"], n) + lam * control["leaves"]
    gap = Fraction(cell["train_errors"] - control["train_errors"], n) + lam * (cell["leaves"] - control["leaves"])
    side = "below" if root < r_th else "above" if root > r_th + frac(rule["band"]) else "band"
    result = "tie" if abs(gap) <= frac(rule["tie_margin"]) else "gap" if gap > 0 else "below_control"
    if (side, result) != (cell["side"], cell["result"]):
        problems.append(f"recorded {cell['side']}/{cell['result']} but the counts give {side}/{result}")
    predicted = {"below": "tie", "above": "gap"}.get(side)
    reading = export.get("reading") or {}
    expect = {"predicted": predicted, "observed": result, "rule_agrees": None if predicted is None else predicted == result}
    if reading != expect:
        problems.append(f"reading {reading} does not follow from the counts, expected {expect}")
    return problems


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    export = json.load(open(argv[1]))
    data_path = argv[2] if len(argv) > 2 else next((p for p in DEFAULT_DATA if os.path.exists(p)), None)
    if data_path is None:
        print("export check FAIL: no data.json found; build the site first")
        return 1
    problems = check(export, json.load(open(data_path)))
    for p in problems:
        print("FAIL", p)
    case = export.get("case") or {}
    print(f"export check {'FAIL' if problems else 'PASS'}: fold {case.get('fold')} dose {case.get('dose')}, "
          f"{len(export.get('claim_ids') or [])} claim ids")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

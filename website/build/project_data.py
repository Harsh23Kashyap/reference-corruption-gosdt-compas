"""Write public/data.json from validated results only. Fails if a validation did not pass, a validated input changed
after it was checked, or the clean rerun did not match."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")

# PROTOCOL.md: a tie is |delta R| <= 0.001; a cell whose root bound sits over R_th by 0.005 or less is in the band.
RULE = {"tie_margin": 0.001, "band": 0.005, "lambda": 0.001}
SAVED = {"fold": 3, "dose": 0.02}
CELL_FIELDS = ("fold", "dose", "side", "result", "ref_train_errors", "n_train", "root_guess_bound", "control_objective",
               "delta_R", "theorem43_bound", "bound_holds", "slack_share", "status", "train_errors", "leaves", "depth",
               "train_acc", "test_acc")
CONTROL_FIELDS = ("fold", "status", "train_errors", "n_train", "n_test", "leaves", "depth", "objective", "train_acc", "test_acc")
CLAIM_FIELDS = ("id", "text", "label", "display_values", "evidence")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True, "clean rerun did not match"

    primary = load("results/primary.json")
    with open(os.path.join(PKG, primary["source"])) as f:
        arms = [json.loads(line) for line in f if line.strip()]
    controls = sorted(({k: r[k] for k in CONTROL_FIELDS} for r in arms if r["arm"] == "th"), key=lambda r: r["fold"])
    cells = sorted(({k: r[k] for k in CELL_FIELDS} for r in primary["cell_rows"]), key=lambda r: (r["fold"], r["dose"]))
    assert len(controls) == 5 and len(cells) == 40, "unexpected cohort size"
    assert any(c["fold"] == SAVED["fold"] and c["dose"] == SAVED["dose"] for c in cells), "saved cell missing"

    claims = load("claims.json")["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in CLAIM_FIELDS} for c in claims],
        "rule": RULE,
        "doses": sorted({c["dose"] for c in cells}),
        "controls": controls,
        "cells": cells,
        "saved": SAVED,
        "rerun_matched": rerun["matched"],
        "validation_passed": True,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), data["data_sha256"])


if __name__ == "__main__":
    main()

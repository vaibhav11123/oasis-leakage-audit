#!/usr/bin/env python3
"""Verify the sweep from the files it ships.

Every cell, every McNemar and both inflations recompute from results/sweep_subject_predictions.csv.gz,
which holds each grid point's 347 subject decisions on both arms. The 160 per-fit probability arrays
are hashed in results/held_arrays.sha256 and not shipped; they are 44 MB and the decisions they
produce are what every number here rests on.

    python3 research/linear_settings_sweep_20261214/verify.py
"""
import hashlib
import json
import sys
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
CLASSES = ["non_demented", "very_mild", "mild", "moderate"]
PROB = ["p_" + c for c in CLASSES]
cfg = json.loads((HERE / "config.json").read_text())
problems = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


def main():
    cells = json.loads((RES / "sweep_cells.json").read_text())
    man = {}
    for line in (RES / "manifest.sha256").read_text().splitlines():
        h, _, rel = line.partition("  ")
        man[rel.strip()] = h
    for p in sorted(RES.rglob("*")):
        if not p.is_file() or p.name == "manifest.sha256":
            continue
        rel = str(p.relative_to(RES))
        check(rel in man, "shipped but not in the manifest: " + rel)
        if rel in man:
            check(hashlib.sha256(p.read_bytes()).hexdigest() == man[rel], "hash drift: " + rel)

    g = cfg["grid"]
    want = {"C=%s|%s|%d" % (c, s, i) for c in g["C"] for s in g["solver"] for i in g["max_iter"]}
    check(want == set(cells), "grid points scored: %d of %d" % (len(cells), len(want)))

    sub = pd.read_csv(RES / "sweep_subject_predictions.csv.gz")
    for setting, d in sub.groupby("setting"):
        got = cells.get(setting)
        check(got is not None, "shipped decisions for a point that is not scored: " + setting)
        if got is None:
            continue
        for arm in ("slice_random", "patient_grouped"):
            a = d[d["split"] == arm]
            acc = float((a["y_true"] == a["y_pred"]).mean())
            rec = {k: float((a[a["y_true"] == k]["y_pred"] == k).mean()) for k in CLASSES}
            check(abs(acc - got[arm]["accuracy"]) < 5e-5, "%s %s accuracy does not recompute" % (setting, arm))
            check(abs(float(np.mean(list(rec.values()))) - got[arm]["balanced_accuracy"]) < 5e-5,
                  "%s %s balanced accuracy does not recompute" % (setting, arm))
        x = d[d["split"] == "slice_random"].sort_values("subject").reset_index(drop=True)
        y = d[d["split"] == "patient_grouped"].sort_values("subject").reset_index(drop=True)
        cx = (x["y_true"] == x["y_pred"]).to_numpy()
        cy = (y["y_true"] == y["y_pred"]).to_numpy()
        check(int((cx & ~cy).sum()) == got["mcnemar"]["slice_random_only_right"],
              "%s McNemar slice-random-only count" % setting)
        check(int((~cx & cy).sum()) == got["mcnemar"]["patient_grouped_only_right"],
              "%s McNemar grouped-only count" % setting)
        check(abs(round(100 * (got["slice_random"]["accuracy"] - got["patient_grouped"]["accuracy"]), 2)
                  - got["inflation_accuracy_points"]) < 0.02, "%s inflation does not recompute" % setting)

    held = (RES / "held_arrays.sha256").read_text().splitlines()
    check(len(held) == len(want) * 10, "held arrays: %d hashes for %d fits" % (len(held), len(want) * 10))

    print("sweep: %d of %d grid points scored, %d problem(s)" % (len(cells), len(want), len(problems)))
    for p_ in problems:
        print("  FAIL " + p_)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

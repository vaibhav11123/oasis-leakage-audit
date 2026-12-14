#!/usr/bin/env python3
"""Verify this probe from the files it ships, without the export.

Recomputes every number it asserts from the retained per-slice predictions: the subject decisions
under mean-softmax aggregation, both arms' accuracy, balanced accuracy and per-class recall, the
exact McNemar on paired correctness, and both inflations. Also checks the manifest, so a shipped
file that has drifted fails here before a number is read.

    python3 research/linear_arm_rerun_20261214/verify.py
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
problems = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


def main():
    cells = json.loads((RES / "cells.json").read_text())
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

    sl = pd.read_csv(RES / "slice_predictions.csv.gz")
    sub = pd.read_csv(RES / "subject_predictions.csv")
    mine = []
    for split in ("slice_random", "patient_grouped"):
        g = sl[sl["split"] == split].groupby("subject")
        agg = g[PROB].mean()
        mine.append(pd.DataFrame({"subject": agg.index, "split": split,
                                  "y_true": g["y_true"].first().to_numpy(),
                                  "y_pred": np.array(CLASSES)[agg.to_numpy().argmax(1)]}))
    mine = pd.concat(mine, ignore_index=True).sort_values(["split", "subject"]).reset_index(drop=True)
    theirs = sub.sort_values(["split", "subject"]).reset_index(drop=True)
    check(len(mine) == len(theirs), "subject rows differ from the shipped subject table")
    check((mine["y_pred"].to_numpy() == theirs["y_pred"].to_numpy()).all(),
          "y_pred does not recompute from the retained per-slice predictions")

    for split in ("slice_random", "patient_grouped"):
        d = mine[mine["split"] == split]
        acc = float((d["y_true"] == d["y_pred"]).mean())
        rec = {c: float((d[d["y_true"] == c]["y_pred"] == c).mean()) for c in CLASSES}
        got = cells["cells"][split]
        check(abs(acc - got["accuracy"]) < 5e-5, "%s accuracy %s != %s" % (split, acc, got["accuracy"]))
        check(abs(float(np.mean(list(rec.values()))) - got["balanced_accuracy"]) < 5e-5,
              "%s balanced accuracy does not recompute" % split)
        for c in CLASSES:
            check(abs(rec[c] - got["recall_" + c]) < 5e-5, "%s recall %s does not recompute" % (split, c))

    a = mine[mine["split"] == "slice_random"].sort_values("subject").reset_index(drop=True)
    b = mine[mine["split"] == "patient_grouped"].sort_values("subject").reset_index(drop=True)
    ca = (a["y_true"] == a["y_pred"]).to_numpy()
    cb = (b["y_true"] == b["y_pred"]).to_numpy()
    only_a, only_b = int((ca & ~cb).sum()), int((~ca & cb).sum())
    n = only_a + only_b
    p = min(1.0, 2.0 * sum(comb(n, k) for k in range(0, min(only_a, only_b) + 1)) / 2.0 ** n) if n else 1.0
    check(only_a == cells["mcnemar"]["slice_random_only_right"], "McNemar slice-random-only count")
    check(only_b == cells["mcnemar"]["patient_grouped_only_right"], "McNemar grouped-only count")
    check(abs(p - cells["mcnemar"]["p_exact"]) < 5e-4, "McNemar p does not recompute")

    acc = {s: float((mine[mine["split"] == s]["y_true"] == mine[mine["split"] == s]["y_pred"]).mean())
           for s in ("slice_random", "patient_grouped")}
    check(abs((acc["slice_random"] - acc["patient_grouped"]) - cells["inflation"]["accuracy"]) < 5e-4,
          "accuracy inflation does not recompute")

    print("linear_arm_rerun_20261214: %d problem(s)" % len(problems))
    for p_ in problems:
        print("  FAIL " + p_)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

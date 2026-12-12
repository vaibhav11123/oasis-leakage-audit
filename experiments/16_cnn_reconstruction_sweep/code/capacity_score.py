#!/usr/bin/env python3
"""Score the declared capacity probe: same recipe at wider widths.

Reads work/capacity/state/probs_<cap>_<arm>_<fold>.npz, aggregates with the
repository's rule, scores the four cells with metrics.py, and prints every cell of
every capacity. Nothing is selected.

Writes results/capacity_probe.json and results/capacity_probe.md.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import metrics as M

RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
STATE = WORK / "capacity/state"
RES = RUN / "results"
RES.mkdir(exist_ok=True)
CLASSES = M.CLASSES
PROB = [f"p_{c}" for c in CLASSES]
CAPS = ["16-32-64", "32-64-128", "16-32-64-128"]


def arm_slices(cap, arm):
    idxs, probs = [], []
    for f in range(5):
        if cap == "16-32-64":
            p = WORK / "run1/state" / f"probs_{arm}_{f}.npz"
        else:
            p = STATE / f"probs_{cap}_{arm}_{f}.npz"
        z = np.load(p)
        idxs.append(z["idx"])
        probs.append(z["probs"])
    idx = np.concatenate(idxs)
    pr = np.concatenate(probs)
    o = np.argsort(idx)
    return idx[o], pr[o]


def score(idx, pr, y, subjects):
    df = pd.DataFrame({"subject": subjects, "y_true": np.array(CLASSES)[y],
                       "y_pred": np.array(CLASSES)[pr.argmax(1)]})
    for k, c in enumerate(PROB):
        df[c] = pr[:, k]
    agg = df.groupby("subject").agg({**{c: "mean" for c in PROB}, "y_true": "first",
                                     "y_pred": "size"}).rename(columns={"y_pred": "n"})
    agg["y_pred"] = np.array(CLASSES)[agg[PROB].to_numpy().argmax(axis=1)]
    agg = agg.reset_index().rename(columns={"subject": "subject_id"})
    m = M.cell_metrics(agg)
    out = {}
    for metric in ("accuracy", "balanced_accuracy"):
        lo, hi = M.bootstrap_cell(agg, metric=metric, draws=2000, seed=20261212)
        out[metric] = round(m[metric], 4)
        out[f"{metric}_ci"] = [round(lo, 4), round(hi, 4)]
    out["predicted_counts"] = {c: int((agg["y_pred"] == c).sum()) for c in CLASSES}
    return out, agg.sort_values("subject_id").reset_index(drop=True)


d = np.load(WORK / "idx.npz", allow_pickle=True)
res = {"probe": "declared capacity sweep", "population": "full", "seed": 1234, "epochs": 3,
       "cells": {}}
done = []
for cap in CAPS:
    try:
        ir, prr = arm_slices(cap, "random")
        ig, prg = arm_slices(cap, "grouped")
    except FileNotFoundError:
        print("capacity %s incomplete, skipped" % cap)
        continue
    done.append(cap)
    row = {}
    tabs = {}
    for arm, (i, p) in (("random", (ir, prr)), ("grouped", (ig, prg))):
        c, tab = score(i, p, d["y"][i], d["subj"][i])
        row[arm] = c
        tabs[arm] = tab
    ca = (tabs["random"]["y_true"] == tabs["random"]["y_pred"]).to_numpy()
    cb = (tabs["grouped"]["y_true"] == tabs["grouped"]["y_pred"]).to_numpy()
    b, c2, p = M.mcnemar_exact(ca, cb)
    row["mcnemar"] = {"random_only": b, "grouped_only": c2, "p": p}
    row["inflation"] = {"accuracy": round(row["random"]["accuracy"] - row["grouped"]["accuracy"], 4),
                        "balanced_accuracy": round(row["random"]["balanced_accuracy"] -
                                                   row["grouped"]["balanced_accuracy"], 4)}
    res["cells"][cap] = row
(RES / "capacity_probe.json").write_text(json.dumps(res, indent=2) + "\n")

lines = ["# Declared capacity probe: population full, seed 1234, 3 epochs", "",
         "| capacity | arm | accuracy | balanced accuracy | McNemar | predicted ND/VM/Mild/Mod |",
         "| --- | --- | --- | --- | --- | --- |"]
for cap in done:
    row = res["cells"][cap]
    for arm in ("random", "grouped"):
        c = row[arm]
        pc = c["predicted_counts"]
        lines.append(f"| {cap} | {arm} | {c['accuracy']:.3f} [{c['accuracy_ci'][0]:.3f}, "
                     f"{c['accuracy_ci'][1]:.3f}] | {c['balanced_accuracy']:.3f} "
                     f"[{c['balanced_accuracy_ci'][0]:.3f}, {c['balanced_accuracy_ci'][1]:.3f}] | "
                     f"{row['mcnemar']['random_only']} vs {row['mcnemar']['grouped_only']} "
                     f"(p={row['mcnemar']['p']:.3g}) | "
                     f"{pc['non_demented']}/{pc['very_mild']}/{pc['mild']}/{pc['moderate']} |")
    lines.append(f"| {cap} | **inflation** | {100 * row['inflation']['accuracy']:+.1f} pts | "
                 f"{100 * row['inflation']['balanced_accuracy']:+.1f} pts | | |")
lines += ["", "Published: random 0.772 [0.729, 0.816] / 0.567 [0.515, 0.793]; grouped "
          "0.775 [0.732, 0.818] / 0.285 [0.255, 0.406]; McNemar 49 vs 50, p = 1.0; "
          "inflation -0.3 pts accuracy, 28.2 pts balanced accuracy."]
(RES / "capacity_probe.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

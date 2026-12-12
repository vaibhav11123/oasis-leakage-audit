#!/usr/bin/env python3
"""Score the declared epochs probe: four training budgets, both arms, one seed.

Reads work/run1/state/probs_<arm>_<fold>.npz for the 3-epoch primary run and
work/sweep/state/probs_full_1234_<arm>_<fold>_e<E>.npz for the others, aggregates
with the repository's rule (mean softmax within subject, then argmax), and scores
the four cells, both inflations and the McNemar with the repository's metrics.py.
Nothing is selected: every budget's cells are reported.

Writes results/budget_probe.json and results/budget_probe.md.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import metrics as M

RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
RES = RUN / "results"
RES.mkdir(exist_ok=True)
CLASSES = M.CLASSES
PROB = [f"p_{c}" for c in CLASSES]
SEED, POP = 1234, "full"


def arm_slices(arm, epochs):
    idxs, probs = [], []
    for f in range(5):
        if epochs == 3:
            p = WORK / "run1/state" / f"probs_{arm}_{f}.npz"
        else:
            p = WORK / "sweep/state" / f"probs_{POP}_{SEED}_{arm}_{f}_e{epochs}.npz"
        z = np.load(p)
        idxs.append(z["idx"])
        probs.append(z["probs"])
    return np.concatenate(idxs), np.concatenate(probs)


def subject_table(d):
    idx, pr = arm_slices("grouped", d)
    return idx, pr


def cell(idx, pr, d_idx, y, subjects):
    pred = np.array(CLASSES)[pr.argmax(1)]
    df = pd.DataFrame({"subject": subjects, "y_true": np.array(CLASSES)[y],
                       "y_pred": pred})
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
    out["recalls"] = {c: round(m[f"recall_{c}"], 4) for c in CLASSES}
    return out, agg.sort_values("subject_id").reset_index(drop=True)


d = np.load(WORK / "idx.npz", allow_pickle=True)
subjects_all = d["subj"]

res = {"probe": "declared epochs sweep", "population": POP, "seed": SEED,
       "grid": [1, 2, 3, 5], "cells": {}, "comparison": {}}
published = {"random": {"accuracy": (0.772, 0.729, 0.816), "balanced_accuracy": (0.567, 0.515, 0.793)},
             "grouped": {"accuracy": (0.775, 0.732, 0.818), "balanced_accuracy": (0.285, 0.255, 0.406)}}
available = []
for E in (1, 2, 3, 5):
    row = {}
    tabs = {}
    try:
        idx, pr = arm_slices("random", E)
        idx, pr = arm_slices("grouped", E)
    except FileNotFoundError:
        print("budget %d not complete yet, skipped" % E)
        continue
    available.append(E)
    for arm in ("random", "grouped"):
        idx, pr = arm_slices(arm, E)
        order = np.argsort(idx)
        idx, pr = idx[order], pr[order]
        c, tab = cell(idx, pr, idx, d["y"][idx], subjects_all[idx])
        row[arm] = c
        tabs[arm] = tab
    ca = (tabs["random"]["y_true"] == tabs["random"]["y_pred"]).to_numpy()
    cb = (tabs["grouped"]["y_true"] == tabs["grouped"]["y_pred"]).to_numpy()
    b, c2, p = M.mcnemar_exact(ca, cb)
    row["mcnemar"] = {"random_only": b, "grouped_only": c2, "p": p}
    row["inflation"] = {
        "accuracy": round(row["random"]["accuracy"] - row["grouped"]["accuracy"], 4),
        "balanced_accuracy": round(row["random"]["balanced_accuracy"] -
                                   row["grouped"]["balanced_accuracy"], 4)}
    res["cells"][str(E)] = row
res["published"] = published
(RES / "budget_probe.json").write_text(json.dumps(res, indent=2) + "\n")

lines = ["# Declared epochs probe: population full, seed 1234", "",
         "| epochs | arm | accuracy | balanced accuracy | McNemar | predicted classes ND/VM/Mild/Mod |",
         "| --- | --- | --- | --- | --- | --- |"]
for E in available:
    row = res["cells"][str(E)]
    for arm in ("random", "grouped"):
        c = row[arm]
        pc = c["predicted_counts"]
        lines.append(f"| {E} | {arm} | {c['accuracy']:.3f} [{c['accuracy_ci'][0]:.3f}, "
                     f"{c['accuracy_ci'][1]:.3f}] | {c['balanced_accuracy']:.3f} "
                     f"[{c['balanced_accuracy_ci'][0]:.3f}, {c['balanced_accuracy_ci'][1]:.3f}] | "
                     f"{row['mcnemar']['random_only']} vs {row['mcnemar']['grouped_only']} "
                     f"(p={row['mcnemar']['p']:.3g}) | "
                     f"{pc['non_demented']}/{pc['very_mild']}/{pc['mild']}/{pc['moderate']} |")
    lines.append(f"| {E} | **inflation** | {100 * row['inflation']['accuracy']:+.1f} pts | "
                 f"{100 * row['inflation']['balanced_accuracy']:+.1f} pts | | |")
lines += ["", "Published: random 0.772 [0.729, 0.816] / 0.567 [0.515, 0.793]; grouped "
          "0.775 [0.732, 0.818] / 0.285 [0.255, 0.406]; McNemar 49 vs 50, p = 1.0; "
          "inflation -0.3 pts accuracy, 28.2 pts balanced accuracy."]
(RES / "budget_probe.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

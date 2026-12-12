#!/usr/bin/env python3
"""Run one: assemble the per-slice predictions, aggregate, and score the four cells.

Per-slice export columns (the deliverable of run one):
    split, subject, session, series, slice_index, path, true_label, pred_label,
    p_non_demented, p_very_mild, p_mild, p_moderate

Aggregation is the repository's rule (docs/input-schema.md, aggregate_slices.py):
mean of the per-slice softmax within subject, then argmax. Cells and intervals come
from the repository's own metrics.py (subject bootstrap, 2,000 draws, seed
20261212; balanced accuracy over all four classes; exact McNemar).
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

import metrics as M

RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
STATE = WORK / "run1/state"
OUT = RUN / "predictions"
RES = RUN / "results"
OUT.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)

CLASSES = M.CLASSES
PROB = [f"p_{c}" for c in CLASSES]

d = np.load(WORK / "idx.npz", allow_pickle=True)
N = len(d["y"])
frames = []
per_split_subject = {}

for split in ("slice_random", "patient_grouped"):
    arm = "random" if split == "slice_random" else "grouped"
    idx_all, pr_all = [], []
    for f in range(5):
        z = np.load(STATE / ("probs_%s_%d.npz" % (arm, f)))
        idx_all.append(z["idx"])
        pr_all.append(z["probs"])
    idx = np.concatenate(idx_all)
    pr = np.concatenate(pr_all)
    if len(set(idx.tolist())) != N:
        raise SystemExit(f"{split}: {len(set(idx.tolist()))} slices scored, expected {N}")
    order = np.argsort(idx)
    idx, pr = idx[order], pr[order]
    y = d["y"][idx]
    pred = np.array(CLASSES)[pr.argmax(axis=1)]
    df = pd.DataFrame({
        "split": split,
        "subject": d["subj"][idx],
        "session": d["session"][idx],
        "series": d["series"][idx],
        "slice_index": d["sl"][idx],
        "path": d["path"][idx],
        "true_label": np.array(CLASSES)[y],
        "pred_label": pred,
    })
    for k, c in enumerate(PROB):
        df[c] = pr[:, k].astype(np.float32)
    frames.append(df)

sl = pd.concat(frames, ignore_index=True)
sl = sl.sort_values(["split", "subject", "session", "series", "slice_index"]).reset_index(drop=True)
sl.to_csv(OUT / "run1_slice_predictions.csv.gz", index=False, compression="gzip", float_format="%.6f")

# subject level: mean softmax within subject, then argmax
rows = []
for split, grp in sl.groupby("split"):
    agg = grp.groupby("subject").agg({**{c: "mean" for c in PROB}, "true_label": "first",
                                      "pred_label": "size"}).rename(columns={"pred_label": "n_slices"})
    agg["y_pred"] = np.array(CLASSES)[agg[PROB].to_numpy().argmax(axis=1)]
    agg = agg.reset_index().rename(columns={"true_label": "y_true"})
    agg["split"] = split
    agg["model"] = "cnn-from-scratch"
    rows.append(agg)
sub = pd.concat(rows, ignore_index=True)
sub = sub[["subject_id" if False else "subject", "model", "split", "y_true", "y_pred",
           "n_slices", *PROB]].rename(columns={"subject": "subject_id"})
sub.to_csv(OUT / "run1_subject_predictions.csv", index=False, float_format="%.6f")

# cells
res = {"run": "rebuild-run1-cnn", "n_subjects": int(sub["subject_id"].nunique()),
       "slice_rows": int(len(sl)), "cells": {}, "mcnemar": {}}
for split in ("slice_random", "patient_grouped"):
    df = sub[sub["split"] == split].reset_index(drop=True)
    m = M.cell_metrics(df)
    for metric in ("accuracy", "balanced_accuracy"):
        lo, hi = M.bootstrap_cell(df, metric=metric, draws=2000, seed=20261212)
        m[f"{metric}_ci"] = [round(lo, 4), round(hi, 4)]
    res["cells"][split] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}

a = sub[sub["split"] == "slice_random"].sort_values("subject_id").reset_index(drop=True)
b = sub[sub["split"] == "patient_grouped"].sort_values("subject_id").reset_index(drop=True)
assert (a["subject_id"].to_numpy() == b["subject_id"].to_numpy()).all()
ca = (a["y_true"] == a["y_pred"]).to_numpy()
cb = (b["y_true"] == b["y_pred"]).to_numpy()
bx, cx, p = M.mcnemar_exact(ca, cb)
res["mcnemar"] = {"slice_random_only_right": bx, "patient_grouped_only_right": cx,
                  "p_exact": p, "paired_subjects": int(len(ca))}
res["inflation"] = {
    "accuracy": round(res["cells"]["slice_random"]["accuracy"] -
                      res["cells"]["patient_grouped"]["accuracy"], 4),
    "balanced_accuracy": round(res["cells"]["slice_random"]["balanced_accuracy"] -
                               res["cells"]["patient_grouped"]["balanced_accuracy"], 4)}
res["class_counts_subjects"] = {c: int((a["y_true"] == c).sum()) for c in CLASSES}
res["predicted_counts"] = {
    split: {c: int((sub[sub["split"] == split]["y_pred"] == c).sum()) for c in CLASSES}
    for split in ("slice_random", "patient_grouped")}
res["inputs"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in sorted(STATE.glob("probs_*.npz"))}
res["slice_export_sha256"] = hashlib.sha256(
    (OUT / "run1_slice_predictions.csv.gz").read_bytes()).hexdigest()
res["subject_export_sha256"] = hashlib.sha256(
    (OUT / "run1_subject_predictions.csv").read_bytes()).hexdigest()
(RES / "run1_cells.json").write_text(json.dumps(res, indent=2) + "\n")

published = {"slice_random": {"accuracy": (0.772, 0.729, 0.816),
                              "balanced_accuracy": (0.567, 0.515, 0.793)},
             "patient_grouped": {"accuracy": (0.775, 0.732, 0.818),
                                 "balanced_accuracy": (0.285, 0.255, 0.406)}}
lines = ["# Run one rebuild against the published cells", "",
         "| cell | published | rebuilt | difference | inside published interval |",
         "| --- | --- | --- | --- | --- |"]
for split in ("slice_random", "patient_grouped"):
    for metric in ("accuracy", "balanced_accuracy"):
        pv = published[split][metric]
        rv = res["cells"][split][metric]
        lo, hi = res["cells"][split][f"{metric}_ci"]
        inside = "yes" if pv[1] <= rv <= pv[2] else "no"
        lines.append(f"| {split} {metric} | {pv[0]:.3f} [{pv[1]:.3f}, {pv[2]:.3f}] | "
                     f"{rv:.3f} [{lo:.3f}, {hi:.3f}] | {rv - pv[0]:+.3f} | {inside} |")
lines += ["", f"McNemar: published 49 vs 50, p = 1.0. Rebuilt {bx} vs {cx}, p = {p:.4g}.",
          "", f"Accuracy inflation: published -0.3 points, rebuilt "
          f"{100 * res['inflation']['accuracy']:+.1f} points.",
          f"Balanced-accuracy inflation: published 28.2 points, rebuilt "
          f"{100 * res['inflation']['balanced_accuracy']:+.1f} points."]
(RES / "run1_comparison.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
print(json.dumps(res["predicted_counts"], indent=1))

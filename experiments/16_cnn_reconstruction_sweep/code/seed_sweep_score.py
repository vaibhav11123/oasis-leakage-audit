#!/usr/bin/env python3
"""Factor 3: the declared seed sweep. Five seeds, both arms, population full, 3 epochs.

Reads work/run1/state/probs_<arm>_<fold>.npz for seed 1234 (the primary run) and
work/sweep/state/probs_full_<seed>_<arm>_<fold>_e3.npz for the others, aggregates
with the repository's rule, and reports all four cells and both inflations for every
seed plus their spread. No seed is selected and none is ranked.

Writes results/seed_sweep.json and results/seed_sweep.md.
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
SEEDS = [1234, 20261212, 7, 4242, 9001]


def arm_slices(seed, arm):
    idxs, probs = [], []
    for f in range(5):
        p = (WORK / "run1/state" / f"probs_{arm}_{f}.npz") if seed == 1234 else \
            (WORK / "sweep/state" / f"probs_full_{seed}_{arm}_{f}_e3.npz")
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
res = {"factor": "seed", "population": "full", "epochs": 3, "capacity": "16-32-64",
       "seeds": SEEDS, "per_seed": {}}
for S in SEEDS:
    try:
        ir, prr = arm_slices(S, "random")
        ig, prg = arm_slices(S, "grouped")
    except FileNotFoundError as e:
        print("seed %d incomplete (%s)" % (S, Path(str(e)).name))
        continue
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
    res["per_seed"][str(S)] = row

done = list(res["per_seed"])
if done:
    res["spread"] = {}
    for arm in ("random", "grouped"):
        for metric in ("accuracy", "balanced_accuracy"):
            v = np.array([res["per_seed"][s][arm][metric] for s in done])
            res["spread"][f"{arm}_{metric}"] = {"min": round(float(v.min()), 4),
                                                "max": round(float(v.max()), 4),
                                                "mean": round(float(v.mean()), 4),
                                                "sd": round(float(v.std(ddof=1)), 4) if len(v) > 1 else None}
    for metric in ("accuracy", "balanced_accuracy"):
        v = np.array([res["per_seed"][s]["inflation"][metric] for s in done])
        res["spread"][f"inflation_{metric}"] = {"min": round(float(v.min()), 4),
                                                "max": round(float(v.max()), 4),
                                                "mean": round(float(v.mean()), 4),
                                                "sd": round(float(v.std(ddof=1)), 4) if len(v) > 1 else None}
(RES / "seed_sweep.json").write_text(json.dumps(res, indent=2) + "\n")

lines = ["# Declared seed sweep: population full, 16-32-64, 3 epochs", "",
         "| seed | random acc | random bal | grouped acc | grouped bal | McNemar | inflation acc | inflation bal |",
         "| --- | --- | --- | --- | --- | --- | --- | --- |"]
for S in done:
    r = res["per_seed"][S]
    lines.append(f"| {S} | {r['random']['accuracy']:.3f} | {r['random']['balanced_accuracy']:.3f} | "
                 f"{r['grouped']['accuracy']:.3f} | {r['grouped']['balanced_accuracy']:.3f} | "
                 f"{r['mcnemar']['random_only']} vs {r['mcnemar']['grouped_only']} | "
                 f"{100 * r['inflation']['accuracy']:+.1f} | "
                 f"{100 * r['inflation']['balanced_accuracy']:+.1f} |")
if "spread" in res:
    lines += ["", "| quantity | min | mean | max | sd |", "| --- | --- | --- | --- | --- |"]
    for k, v in res["spread"].items():
        lines.append(f"| {k} | {v['min']:.4f} | {v['mean']:.4f} | {v['max']:.4f} | "
                     f"{v['sd'] if v['sd'] is not None else 'n/a'} |")
lines += ["", "Published: random 0.772 / 0.567; grouped 0.775 / 0.285; McNemar 49 vs 50 at "
          "p = 1.0; inflation -0.3 pts accuracy, +28.2 pts balanced accuracy."]
(RES / "seed_sweep.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

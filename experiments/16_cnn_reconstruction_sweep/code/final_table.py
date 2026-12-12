#!/usr/bin/env python3
"""The complete sweep table: every declared combination, every aggregation, both levels.

Combinations, all of them reported, none selected:
  primary      pop full, seed 1234, 3 epochs, 16-32-64
  epochs       1, 2, 3, 5 at pop full, seed 1234, 16-32-64
  capacity     16-32-64, 32-64-128, 16-32-64-128 at pop full, seed 1234, 3 epochs
  seed         1234, 20261212, 7, 4242, 9001 at pop full, 3 epochs, 16-32-64
  population   full and sample naive folds at each seed, 3 epochs, 16-32-64

Aggregations (SWEEP.md): mean softmax, majority vote (ties to mean softmax),
mean logits. Levels: subject (primary, the paper's) and slice (secondary).

Writes results/all_combinations.csv, results/all_combinations.md and
results/all_combinations.json.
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
EPOCHS = [1, 2, 3, 5]
CAPS = ["16-32-64", "32-64-128", "16-32-64-128"]

d = np.load(WORK / "idx.npz", allow_pickle=True)
Y = d["y"]
SUBJ = d["subj"]


def probs_path(pop, seed, epochs, cap, arm, fold):
    if cap != "16-32-64":
        return WORK / "capacity/state" / f"probs_{cap}_{arm}_{fold}.npz"
    if epochs != 3:
        return WORK / "sweep/state" / f"probs_full_{seed}_{arm}_{fold}_e{epochs}.npz"
    if pop == "sample" and arm == "random":
        return WORK / "sweep/state" / f"probs_sample_{seed}_{arm}_{fold}_e3.npz"
    if seed == 1234:
        return WORK / "run1/state" / f"probs_{arm}_{fold}.npz"
    return WORK / "sweep/state" / f"probs_full_{seed}_{arm}_{fold}_e3.npz"


def arm_slices(pop, seed, epochs, cap, arm):
    idxs, probs = [], []
    for f in range(5):
        z = np.load(probs_path(pop, seed, epochs, cap, arm, f))
        idxs.append(z["idx"])
        probs.append(z["probs"])
    idx = np.concatenate(idxs)
    pr = np.concatenate(probs)
    o = np.argsort(idx)
    return idx[o], pr[o]


def aggregate(idx, pr, y, subjects, rule):
    """subject-level rows under one aggregation rule."""
    pred_slice = pr.argmax(1)
    df = pd.DataFrame({"subject": subjects, "y": y, "ps": pred_slice})
    for k, c in enumerate(PROB):
        df[c] = pr[:, k]
    rows = []
    for sub, g in df.groupby("subject", sort=True):
        p = g[PROB].to_numpy()
        if rule == "mean_softmax":
            v = p.mean(0)
        elif rule == "mean_logits":
            v = np.log(np.clip(p, 1e-12, None)).mean(0)
        else:  # majority vote, ties to mean softmax
            cnt = np.bincount(g["ps"].to_numpy(), minlength=4)
            top = np.flatnonzero(cnt == cnt.max())
            v = p.mean(0)
            if len(top) > 1:
                pick = top[np.argmax(v[top])]
            else:
                pick = top[0]
            v = np.eye(4)[pick]
        rows.append((sub, int(g["y"].iloc[0]), int(np.argmax(v)), *v.tolist()))
    t = pd.DataFrame(rows, columns=["subject_id", "y", "pred", *PROB])
    t["y_true"] = [CLASSES[i] for i in t["y"]]
    t["y_pred"] = [CLASSES[i] for i in t["pred"]]
    return t


def cells(t):
    m = M.cell_metrics(t)
    out = {}
    for metric in ("accuracy", "balanced_accuracy"):
        lo, hi = M.bootstrap_cell(t, metric=metric, draws=2000, seed=20261212)
        out[metric] = round(m[metric], 4)
        out[f"{metric}_ci"] = [round(lo, 4), round(hi, 4)]
    out["predicted"] = {c: int((t["y_pred"] == c).sum()) for c in CLASSES}
    return out


def slice_cells(idx, pr, y):
    yt = np.array(CLASSES)[y]
    yp = np.array(CLASSES)[pr.argmax(1)]
    return {"accuracy": round(float((yt == yp).mean()), 4),
            "balanced_accuracy": round(float(np.mean([(yp[yt == c] == c).mean()
                                                      for c in CLASSES if (yt == c).any()])), 4)}


COMBOS = []
for e in EPOCHS:
    COMBOS.append(("epochs", "full", 1234, e, "16-32-64"))
for c in CAPS:
    COMBOS.append(("capacity", "full", 1234, 3, c))
for s in SEEDS:
    COMBOS.append(("seed", "full", s, 3, "16-32-64"))
for s in SEEDS:
    COMBOS.append(("population", "sample", s, 3, "16-32-64"))
seen, uniq = set(), []
for c in COMBOS:
    if c not in seen:
        seen.add(c)
        uniq.append(c)
COMBOS = uniq

rows, full = [], {}
for label, pop, seed, epochs, cap in COMBOS:
    try:
        ir, prr = arm_slices(pop, seed, epochs, cap, "random")
        ig, prg = arm_slices(pop, seed, epochs, cap, "grouped")
    except FileNotFoundError as e:
        print("skip", label, pop, seed, epochs, cap, Path(str(e)).name)
        continue
    for rule in ("mean_softmax", "majority_vote", "mean_logits"):
        tr = aggregate(ir, prr, Y[ir], SUBJ[ir], rule)
        tg = aggregate(ig, prg, Y[ig], SUBJ[ig], rule)
        cr, cg = cells(tr), cells(tg)
        ca = (tr["y_true"] == tr["y_pred"]).to_numpy()
        cb = (tg["y_true"] == tg["y_pred"]).to_numpy()
        b, c2, p = M.mcnemar_exact(ca, cb)
        sr, sg = slice_cells(ir, prr, Y[ir]), slice_cells(ig, prg, Y[ig])
        rec = dict(factor=label, population=pop, seed=seed, epochs=epochs, capacity=cap,
                   aggregation=rule,
                   random_accuracy=cr["accuracy"], random_accuracy_ci=str(cr["accuracy_ci"]),
                   random_balanced=cr["balanced_accuracy"],
                   random_balanced_ci=str(cr["balanced_accuracy_ci"]),
                   grouped_accuracy=cg["accuracy"], grouped_accuracy_ci=str(cg["accuracy_ci"]),
                   grouped_balanced=cg["balanced_accuracy"],
                   grouped_balanced_ci=str(cg["balanced_accuracy_ci"]),
                   inflation_accuracy=round(cr["accuracy"] - cg["accuracy"], 4),
                   inflation_balanced=round(cr["balanced_accuracy"] - cg["balanced_accuracy"], 4),
                   mcnemar=f"{b} vs {c2}", mcnemar_p=float("%.4g" % p),
                   slice_random_accuracy=sr["accuracy"], slice_grouped_accuracy=sg["accuracy"],
                   slice_random_balanced=sr["balanced_accuracy"],
                   slice_grouped_balanced=sg["balanced_accuracy"],
                   random_pred=str(cr["predicted"]), grouped_pred=str(cg["predicted"]))
        rows.append(rec)
        full[f"{label}|{pop}|{seed}|{epochs}|{cap}|{rule}"] = {"random": cr, "grouped": cg,
                                                             "slice_random": sr,
                                                             "slice_grouped": sg}

t = pd.DataFrame(rows)
t.to_csv(RES / "all_combinations.csv", index=False)
(RES / "all_combinations.json").write_text(json.dumps(full, indent=1) + "\n")

lines = ["# Every declared combination, every aggregation", "",
         "Published: random 0.772 [0.729, 0.816] / 0.567 [0.515, 0.793]; grouped "
         "0.775 [0.732, 0.818] / 0.285 [0.255, 0.406]; McNemar 49 vs 50 at p = 1.0; "
         "inflation -0.3 pts accuracy, +28.2 pts balanced accuracy.", "",
         "| factor | pop | seed | epochs | capacity | aggregation | random acc | random bal | "
         "grouped acc | grouped bal | inflation acc | inflation bal | McNemar |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
for _, r in t.iterrows():
    lines.append(f"| {r.factor} | {r.population} | {r.seed} | {r.epochs} | {r.capacity} | "
                 f"{r.aggregation} | {r.random_accuracy:.3f} | {r.random_balanced:.3f} | "
                 f"{r.grouped_accuracy:.3f} | {r.grouped_balanced:.3f} | "
                 f"{100 * r.inflation_accuracy:+.1f} | {100 * r.inflation_balanced:+.1f} | "
                 f"{r.mcnemar} |")
(RES / "all_combinations.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:6]))
print("... rows:", len(t))
print(t.groupby(["aggregation"]).size().to_dict())

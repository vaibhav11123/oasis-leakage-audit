#!/usr/bin/env python3
"""Sweep the linear arm's three unrecorded settings and score every point on the grid.

    python3 research/linear_settings_sweep_20261214/run.py --work DIR

--work is a directory prepared by research/linear_arm_rerun_20261214 (its X16.npy, manifest/ and
folds). Nothing is tuned during the sweep: the grid is in config.json and was written before any fit
ran, and every point on it is reported whether or not it lands.

Resumable: a point whose ten per-fit arrays all exist is not refitted, so the sweep can be run in
chunks under a wall-clock cap.
"""
import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
CLASSES = ("non_demented", "very_mild", "mild", "moderate")

cfg = json.loads((HERE / "config.json").read_text())
GRID = cfg["grid"]

ap = argparse.ArgumentParser()
ap.add_argument("--work", required=True)
ap.add_argument("--limit", type=float, default=90.0, help="seconds of fitting before returning")
a = ap.parse_args()
work = Path(a.work).resolve()
OUT.mkdir(exist_ok=True)
state = work / "sweep"
state.mkdir(exist_ok=True)

man = pd.read_csv(work / "manifest/images.csv")
X = np.load(work / ("X%d.npy" % cfg["side"]), mmap_mode="r")
y = np.array([CLASSES.index(c) for c in man["class"]])
folds = {arm: pd.read_csv(work / "manifest/splits" / fname)["fold"].to_numpy()
         for arm, fname in (("slice_random", "folds_slice_random.csv"),
                            ("patient_grouped", "folds_patient_grouped.csv"))}

from sklearn.linear_model import LogisticRegression


def tag(c, solver, iters, arm, f):
    return "probs_C%s_%s_it%d_%s_%d.npz" % (c, solver, iters, arm, f)


ALLSUB = []


def score(c, solver, iters):
    sub = []
    for arm in ("slice_random", "patient_grouped"):
        idx, pr = [], []
        for f in range(5):
            z = np.load(state / tag(c, solver, iters, arm, f))
            idx.append(z["idx"]); pr.append(z["probs"])
        idx = np.concatenate(idx); pr = np.concatenate(pr)
        o = np.argsort(idx); idx, pr = idx[o], pr[o]
        # subject decisions: mean of the per-slice probabilities within subject, then argmax, which
        # is the repository's aggregation rule. A subject's slices can sit in several folds under the
        # slice-random arm, so the mean is taken over all of them at once, not fold by fold.
        sl = pd.DataFrame({"subject": man["subject"].to_numpy()[idx],
                           "y_true": np.array(CLASSES)[y[idx]],
                           **{"p_" + c: pr[:, k] for k, c in enumerate(CLASSES)}})
        agg = sl.groupby("subject").agg({**{"p_" + c: "mean" for c in CLASSES}, "y_true": "first"})
        sub.append(pd.DataFrame({"split": arm, "subject": agg.index, "y_true": agg["y_true"].to_numpy(),
                                 "y_pred": np.array(CLASSES)[agg[["p_" + c for c in CLASSES]].to_numpy().argmax(1)]}))
    sub = pd.concat(sub, ignore_index=True)
    sub.insert(0, "setting", "C=%s|%s|%d" % (c, solver, iters))
    ALLSUB.append(sub)
    out = {}
    for arm in ("slice_random", "patient_grouped"):
        d = sub[sub["split"] == arm]
        acc = float((d["y_true"] == d["y_pred"]).mean())
        rec = {k: float((d[d["y_true"] == k]["y_pred"] == k).mean()) for k in CLASSES}
        out[arm] = {"accuracy": round(acc, 4), "balanced_accuracy": round(float(np.mean(list(rec.values()))), 4),
                    **{"recall_" + k: round(v, 4) for k, v in rec.items()}}
    a_ = sub[sub["split"] == "slice_random"].sort_values("subject").reset_index(drop=True)
    b_chk = sub[sub["split"] == "patient_grouped"].sort_values("subject").reset_index(drop=True)
    assert len(a_) == len(b_chk) == 347, (len(a_), len(b_chk))
    assert (a_["subject"].to_numpy() == b_chk["subject"].to_numpy()).all()
    b_ = sub[sub["split"] == "patient_grouped"].sort_values("subject").reset_index(drop=True)
    ca = (a_["y_true"] == a_["y_pred"]).to_numpy(); cb = (b_["y_true"] == b_["y_pred"]).to_numpy()
    out["mcnemar"] = {"slice_random_only_right": int((ca & ~cb).sum()),
                      "patient_grouped_only_right": int((~ca & cb).sum())}
    out["inflation_accuracy_points"] = round(100 * (out["slice_random"]["accuracy"] - out["patient_grouped"]["accuracy"]), 2)
    out["inflation_balanced_points"] = round(100 * (out["slice_random"]["balanced_accuracy"] - out["patient_grouped"]["balanced_accuracy"]), 2)
    return out


t0 = time.time()
done = {}
for c, solver, iters in itertools.product(GRID["C"], GRID["solver"], GRID["max_iter"]):
    missing = [f for arm in ("slice_random", "patient_grouped") for f in range(5)
               if not (state / tag(c, solver, iters, arm, f)).exists()]
    if missing:
        if time.time() - t0 > a.limit:
            print("time limit; %d of %d points complete" % (len(done), 3 * len(GRID["C"]) * len(GRID["solver"]) * len(GRID["max_iter"])))
            break
        for arm in ("slice_random", "patient_grouped"):
            for f in range(5):
                dst = state / tag(c, solver, iters, arm, f)
                if dst.exists():
                    continue
                tr = np.where(folds[arm] != f)[0]
                ev = np.where(folds[arm] == f)[0]
                clf = LogisticRegression(C=c, solver=solver, max_iter=iters, n_jobs=1)
                clf.fit(np.asarray(X[tr], dtype=np.float32) / 255.0, y[tr])
                pr = clf.predict_proba(np.asarray(X[ev], dtype=np.float32) / 255.0)
                np.savez_compressed(dst, idx=ev, probs=pr.astype(np.float32))
                print("fit C=%s %s it=%s %s fold %d" % (c, solver, iters, arm, f), flush=True)
    done["C=%s|%s|%d" % (c, solver, iters)] = score(c, solver, iters)
    (OUT / "sweep_cells.json").write_text(json.dumps(done, indent=1) + "\n")

if ALLSUB:
    pd.concat(ALLSUB, ignore_index=True).to_csv(
        OUT / "sweep_subject_predictions.csv.gz", index=False, compression="gzip", float_format="%.6f")
held = sorted(state.glob("probs_*.npz"))
(OUT / "held_arrays.sha256").write_text("".join(
    "%s  %s\n" % (__import__("hashlib").sha256(q.read_bytes()).hexdigest(), q.name) for q in held))
print("%d point(s) scored in %.0fs; %d per-fit arrays hashed and not shipped (44 MB), the subject "
      "decisions they produce are shipped in results/sweep_subject_predictions.csv.gz" % (len(done), time.time() - t0, len(held)))
for k, v in done.items():
    print("%-28s sr %.4f/%.4f  pg %.4f/%.4f  mcnemar %d vs %d  infl %+.2f/%+.2f"
          % (k, v["slice_random"]["accuracy"], v["slice_random"]["balanced_accuracy"],
             v["patient_grouped"]["accuracy"], v["patient_grouped"]["balanced_accuracy"],
             v["mcnemar"]["slice_random_only_right"], v["mcnemar"]["patient_grouped_only_right"],
             v["inflation_accuracy_points"], v["inflation_balanced_points"]))

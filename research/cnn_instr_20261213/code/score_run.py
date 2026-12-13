#!/usr/bin/env python3
"""Score the instrumented run from its retained per-slice arrays alone (ROW 7 check, ROW 8 table).

Each cell also carries the do-nothing baseline (answer non_demented for every subject); see
artifacts/baseline.json for the standalone version and code/baseline_check.py for its logic.

Reads only artifacts/<arm>_<fold>/slices.npz. Writes metrics.json + row8_cancellation.json.
Subject prediction = mean of per-slice softmax within subject, then argmax (the repository's
aggregation). Intervals resample subjects, 2,000 draws, seed 20261212; McNemar exact.
"""
import json, sys
from pathlib import Path
import numpy as np

RUN = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
sys.path.insert(0, "/downloads/work/repo/experiments/16_cnn_reconstruction_sweep/code")
import metrics as M

CLASSES = M.CLASSES
ARMS = tuple(a for a in ("random", "grouped") if (RUN / "artifacts" / f"{a}_0" / "slices.npz").exists())
HIST = {  # claim rows C01..C07 and N10, as the claim table prints them
    "C01_accuracy_random": 0.772, "C01_ci": [0.729, 0.816],
    "C02_balanced_random": 0.567, "C02_ci": [0.515, 0.793],
    "C03_accuracy_grouped": 0.775, "C04_balanced_grouped": 0.285,
    "C05_mcnemar": [49, 50, 1.0], "C06_inflation_accuracy_points": -0.3,
    "C07_inflation_balanced_points": 28.2,
    "N10_recall": {"non_demented": 0.808, "very_mild": 0.603, "mild": 0.857, "moderate": 0.000},
}

def load(arm):
    probs, y, subj, path, sl = [], [], [], [], []
    for f in range(5):
        d = RUN / "artifacts" / f"{arm}_{f}"
        z = np.load(d / "slices.npz", allow_pickle=True)
        probs.append(z["probs"]); y.append(z["keys_y"]); subj.append(z["keys_subject"])
        path.append(z["keys_path"]); sl.append(z["keys_slice"])
    return (np.concatenate(probs), np.concatenate(y), np.concatenate(subj),
            np.concatenate(path), np.concatenate(sl))

def subject_table(probs, y, subj):
    subs = sorted(set(subj.tolist()))
    rows = []
    for s in subs:
        m = subj == s
        p = probs[m].mean(axis=0)
        yy = int(y[m][0])
        assert (y[m] == yy).all()
        rows.append({"subject": s, "y": yy, "pred": int(p.argmax()), "p": p, "n": int(m.sum())})
    return rows

def boot(rows, rng, n=2000):
    y = np.array([r["y"] for r in rows]); yh = np.array([r["pred"] for r in rows])
    accs, bas = [], []
    for _ in range(n):
        i = rng.integers(0, len(rows), len(rows))
        yc = np.array([CLASSES[v] for v in y[i]]); yhc = np.array([CLASSES[v] for v in yh[i]])
        accs.append(M.accuracy(yc, yhc)); bas.append(M.balanced_accuracy(yc, yhc))
    return [float(np.percentile(accs, 2.5)), float(np.percentile(accs, 97.5))], \
           [float(np.percentile(bas, 2.5)), float(np.percentile(bas, 97.5))]

def mcnemar(a, b):
    # a, b: dict subject -> pred ; y from a
    only_a = only_b = 0
    for s in a:
        ca = a[s]["pred"] == a[s]["y"]; cb = b[s]["pred"] == b[s]["y"]
        if ca and not cb: only_a += 1
        elif cb and not ca: only_b += 1
    n = only_a + only_b
    if n == 0: return only_a, only_b, 1.0
    from math import comb
    k = min(only_a, only_b)
    p = sum(comb(n, i) for i in range(0, k + 1)) / 2 ** n * 2
    return only_a, only_b, float(min(1.0, p))

out = {"run_id": "cnn_instr_20261213", "cells": {}, "bootstrap": {}}
tables = {}
for arm in ARMS:
    probs, y, subj, path, sl = load(arm)
    rows = subject_table(probs, y, subj)
    tables[arm] = {r["subject"]: r for r in rows}
    yv = np.array([r["y"] for r in rows]); yh = np.array([r["pred"] for r in rows])
    cell = M.cell_metrics(__import__("pandas").DataFrame({
        "y_true": [CLASSES[i] for i in yv], "y_pred": [CLASSES[i] for i in yh],
        **{f"p_{c}": [r["p"][i] for r in rows] for i, c in enumerate(CLASSES)}}))
    cell["slice_accuracy"] = float((probs.argmax(1) == y).mean())
    # do-nothing baseline, inside the cell from here on: a classifier that answers non_demented
    # for every subject. Added after this run's metrics.json was produced, so the shipped file
    # does not carry it; the next run will.
    dn_correct = int((yv == 0).sum())
    cell["do_nothing"] = {"rule": "answer non_demented for every subject",
                          "correct": dn_correct,
                          "accuracy": float((yv == 0).mean()),
                          "balanced_accuracy": 1.0 / len(CLASSES)}
    cell["correct"] = int((yv == yh).sum())
    cell["correct_minus_do_nothing"] = cell["correct"] - dn_correct
    cell["n_slices"] = int(len(y))
    out["cells"][arm] = cell
    rng = np.random.default_rng(20261212)
    ci_a, ci_b = boot(rows, rng)
    out["bootstrap"][arm] = {"accuracy_ci": ci_a, "balanced_accuracy_ci": ci_b}

if len(ARMS) < 2:
    out["incomplete"] = ("only %s arm present; inflation, McNemar and C01/C02/C05/C06/C07 are not computed" % ARMS[0])
    (RUN / "artifacts/metrics.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1)); raise SystemExit(0)
r, g = out["cells"]["random"], out["cells"]["grouped"]
out["inflation"] = {"accuracy_points": round(100 * (r["accuracy"] - g["accuracy"]), 2),
                    "balanced_points": round(100 * (r["balanced_accuracy"] - g["balanced_accuracy"]), 2)}
oa, ob, p = mcnemar(tables["random"], tables["grouped"])
out["mcnemar"] = {"random_only_right": oa, "grouped_only_right": ob, "p_exact": p}

# ---------- ROW 8: cancellation against the six quoted rows ----------
n_per = {c: sum(1 for s in tables["random"] if tables["random"][s]["y"] == i) for i, c in enumerate(CLASSES)}
N = len(tables["random"])
def contribution(arm, hist):
    rec = out["cells"][arm]
    parts = {}
    for c in CLASSES:
        new = rec[f"recall_{c}"]
        parts[c] = {"n_subjects": n_per[c], "historical_recall": hist[c],
                    "new_recall": round(new, 4), "recall_change": round(new - hist[c], 4),
                    "accuracy_contribution": round(n_per[c] / N * (new - hist[c]), 4)}
    return parts, round(sum(v["accuracy_contribution"] for v in parts.values()), 4)

parts, total = contribution("random", HIST["N10_recall"])
row8 = {
  "cohort": {"subjects": N, "slices": out["cells"]["random"]["n_slices"],
             "class_subjects": n_per, "class_slices": [int((np.concatenate([np.load(RUN/"artifacts"/f"random_{f}"/"slices.npz")["keys_y"] for f in range(5)]) == i).sum()) for i in range(4)]},
  "rows": [
    {"claim_id": "C01", "quantity": "accuracy, slice-random, subject level",
     "historical": HIST["C01_accuracy_random"], "historical_interval": HIST["C01_ci"],
     "new": round(r["accuracy"], 4), "new_interval": [round(v, 4) for v in out["bootstrap"]["random"]["accuracy_ci"]],
     "difference": round(r["accuracy"] - HIST["C01_accuracy_random"], 4)},
    {"claim_id": "C02", "quantity": "balanced accuracy, slice-random, subject level",
     "historical": HIST["C02_balanced_random"], "historical_interval": HIST["C02_ci"],
     "new": round(r["balanced_accuracy"], 4), "new_interval": [round(v, 4) for v in out["bootstrap"]["random"]["balanced_accuracy_ci"]],
     "difference": round(r["balanced_accuracy"] - HIST["C02_balanced_random"], 4)},
    {"claim_id": "C03", "quantity": "accuracy, patient-grouped, subject level",
     "historical": HIST["C03_accuracy_grouped"], "new": round(g["accuracy"], 4),
     "new_interval": [round(v, 4) for v in out["bootstrap"]["grouped"]["accuracy_ci"]],
     "difference": round(g["accuracy"] - HIST["C03_accuracy_grouped"], 4)},
    {"claim_id": "C04", "quantity": "balanced accuracy, patient-grouped, subject level",
     "historical": HIST["C04_balanced_grouped"], "new": round(g["balanced_accuracy"], 4),
     "new_interval": [round(v, 4) for v in out["bootstrap"]["grouped"]["balanced_accuracy_ci"]],
     "difference": round(g["balanced_accuracy"] - HIST["C04_balanced_grouped"], 4)},
    {"claim_id": "C05", "quantity": "McNemar, slice-random vs patient-grouped, subject level",
     "historical": HIST["C05_mcnemar"], "new": [oa, ob, p], "difference": "direction " + ("same" if (oa > ob) == (49 > 50) else "reversed")},
    {"claim_id": "C06", "quantity": "accuracy inflation, points",
     "historical": HIST["C06_inflation_accuracy_points"], "new": out["inflation"]["accuracy_points"],
     "difference": round(out["inflation"]["accuracy_points"] - HIST["C06_inflation_accuracy_points"], 2)},
    {"claim_id": "C07", "quantity": "balanced-accuracy inflation, points",
     "historical": HIST["C07_inflation_balanced_points"], "new": out["inflation"]["balanced_points"],
     "difference": round(out["inflation"]["balanced_points"] - HIST["C07_inflation_balanced_points"], 2)},
    {"claim_id": "N10", "quantity": "per-class recall, slice-random, subject level",
     "historical": HIST["N10_recall"], "new": {c: round(r[f"recall_{c}"], 4) for c in CLASSES},
     "difference": {c: round(r[f"recall_{c}"] - HIST["N10_recall"][c], 4) for c in CLASSES}},
  ],
  "class_contribution_to_accuracy_difference_from_N10": {"parts": parts, "sum": total,
      "check_against_C01_difference": round(r["accuracy"] - HIST["C01_accuracy_random"], 4)},
}
# per-class contribution to the accuracy *inflation* (random minus grouped)
infl_parts = {}
for i, c in enumerate(CLASSES):
    infl_parts[c] = {"n_subjects": n_per[c],
                     "random_recall": round(r[f"recall_{c}"], 4), "grouped_recall": round(g[f"recall_{c}"], 4),
                     "accuracy_contribution_points": round(100 * n_per[c] / N * (r[f"recall_{c}"] - g[f"recall_{c}"]), 2)}
row8["class_contribution_to_accuracy_inflation"] = {"parts": infl_parts,
    "sum_points": round(sum(v["accuracy_contribution_points"] for v in infl_parts.values()), 2),
    "inflation_points": out["inflation"]["accuracy_points"]}

(RUN / "artifacts/metrics.json").write_text(json.dumps(out, indent=1) + "\n")
(RUN / "artifacts/row8_cancellation.json").write_text(json.dumps(row8, indent=1) + "\n")
print(json.dumps(out, indent=1))
print("ROW8 class contributions sum", total, "vs C01 difference", round(r["accuracy"] - HIST["C01_accuracy_random"], 4))
print("inflation parts sum", row8["class_contribution_to_accuracy_inflation"]["sum_points"], "vs", out["inflation"]["accuracy_points"])

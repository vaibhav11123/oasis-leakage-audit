#!/usr/bin/env python3
"""SCORE: regenerate the four cells from saved out-of-fold probabilities, fitting nothing.

    python3 score.py --work DIR --state DIR --out results

Reads only the manifest, the two fold files and the ten per-fold probability arrays. Verifies
coverage and leakage, then reports slice-level and patient-level cells for both split policies,
the exact McNemar on paired patient correctness, and a patient bootstrap (stratified by class,
the repository's current convention) of each cell and of the paired gaps.

Per-patient sufficient statistics are precomputed once, so a draw is O(347) rather than O(86,437).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
ARMS = ("slice_random", "patient_grouped")


def acc(y, p):
    return float((y == p).mean())


def bal(y, p):
    present = [c for c in CLASSES if (y == c).any()]
    return float(np.mean([(p[y == c] == c).mean() for c in present]))


def recall(y, p):
    return {c: float((p[y == c] == c).mean()) for c in CLASSES if (y == c).any()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261212)
    a = ap.parse_args()
    work, state = Path(a.work).resolve(), Path(a.state).resolve()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    # ---- run metadata, from the run's own config and receipts rather than from this file
    # The scorer used to stamp a hardcoded run id and a cap of 200 into every cells.json it wrote,
    # which is how a converged run's table came to carry the id of the truncated run it replaced.
    # It now reads both from config.json and from the per-fold receipts, and refuses mixed metadata.
    cfg = json.load(open(Path(__file__).resolve().parent / "config.json", encoding="utf-8"))
    run_id = cfg.get("run_id") or cfg.get("run")
    params = cfg.get("params") or {}
    recipe = {"input": params.get("input"), "classifier": params.get("classifier"),
              "C": params.get("C"), "max_iter": params.get("max_iter"),
              "tol": params.get("tol"), "solver": params.get("solver"),
              "aggregation": params.get("aggregation"),
              "folds": "5, seed 20261212, experiments/01_four_cells/make_splits.py"}
    if not run_id or params.get("max_iter") is None:
        sys.exit("config.json carries no run_id or no max_iter; refusing to stamp a table")
    fits, receipts = {}, sorted(state.glob("meta_*.json"))
    for path in receipts:
        meta = json.load(open(path, encoding="utf-8"))
        if meta.get("run") not in (None, run_id):
            sys.exit("%s is from run %r, not %r: mixed fold metadata" % (path.name, meta.get("run"), run_id))
        if meta.get("max_iter") not in (None, params.get("max_iter")):
            sys.exit("%s was fitted at max_iter %r, not %r: mixed fold metadata"
                     % (path.name, meta.get("max_iter"), params.get("max_iter")))
        fits[path.stem.replace("meta_", "")] = {"n_iter": meta.get("n_iter"),
                                                "max_iter": meta.get("max_iter")}
    if len(receipts) not in (0, 10):
        sys.exit("found %d receipts, expected 10: refusing a partial fit record" % len(receipts))

    man = pd.read_csv(work / "manifest" / "images.csv")
    n = len(man)
    y_slice = np.array([CLASSES.index(c) for c in man["class"]])
    subject = man["subject"].to_numpy()
    folds = {arm: pd.read_csv(work / "manifest" / "splits" / ("folds_%s.csv" % arm))["fold"].to_numpy()
             for arm in ARMS}

    # ---- coverage and leakage checks, before any number is read
    checks = {}
    oof = {}
    idx_by_arm = {}
    for arm in ARMS:
        idx, pr = [], []
        for f in range(5):
            z = np.load(state / ("probs_%s_%d.npz" % (arm, f)))
            idx.append(z["idx"])
            pr.append(z["probs"])
        idx = np.concatenate(idx)
        pr = np.concatenate(pr)
        order = np.argsort(idx)
        idx, pr = idx[order], pr[order]
        checks["%s_one_prediction_per_slice" % arm] = bool(
            len(idx) == n and np.array_equal(idx, np.arange(n)))
        checks["%s_prob_rows_sum_to_one" % arm] = bool(np.allclose(pr.sum(1), 1.0, atol=1e-5))
        oof[arm] = pr
        idx_by_arm[arm] = idx
        worst_subj = 0
        worst_img = 0
        for f in range(5):
            ev_mask = folds[arm] == f
            tr_mask = ~ev_mask
            worst_subj = max(worst_subj, len(set(subject[ev_mask]) & set(subject[tr_mask])))
            worst_img = max(worst_img, len(set(np.where(ev_mask)[0]) & set(np.where(tr_mask)[0])))
        checks["%s_max_patients_shared_fold_and_train" % arm] = int(worst_subj)
        checks["%s_max_images_shared_fold_and_train" % arm] = int(worst_img)
    checks["same_slice_coverage_across_arms"] = bool(
        np.array_equal(idx_by_arm["slice_random"], idx_by_arm["patient_grouped"]))
    checks["patient_grouped_zero_patient_overlap"] = bool(
        checks["patient_grouped_max_patients_shared_fold_and_train"] == 0)

    # ---- slice level
    cells = {}
    for arm in ARMS:
        pred = np.array(CLASSES)[oof[arm].argmax(1)]
        cells[arm] = {"slice_level": {
            "n_slices": int(n),
            "accuracy": round(acc(np.array(CLASSES)[y_slice], pred), 4),
            "balanced_accuracy": round(bal(np.array(CLASSES)[y_slice], pred), 4),
            "support": {c: int((man["class"] == c).sum()) for c in CLASSES},
            "recall": {k: round(v, 4) for k, v in recall(np.array(CLASSES)[y_slice], pred).items()},
        }}

    # ---- patient level: mean probabilities within patient, then argmax
    pat = {}
    for arm in ARMS:
        df = pd.DataFrame(oof[arm], columns=["p_" + c for c in CLASSES])
        df["subject"] = subject
        df["y"] = man["class"].to_numpy()
        g = df.groupby("subject", sort=True).agg({**{"p_" + c: "mean" for c in CLASSES},
                                                  "y": "first", "subject": "size"})
        g = g.rename(columns={"subject": "n_slices"})
        g["pred"] = np.array(CLASSES)[g[["p_" + c for c in CLASSES]].to_numpy().argmax(1)]
        pat[arm] = g
        cells[arm]["patient_level"] = {
            "n_patients": int(len(g)),
            "accuracy": round(acc(g["y"].to_numpy(), g["pred"].to_numpy()), 4),
            "balanced_accuracy": round(bal(g["y"].to_numpy(), g["pred"].to_numpy()), 4),
            "support": {c: int((g["y"] == c).sum()) for c in CLASSES},
            "recall": {k: round(v, 4) for k, v in
                       recall(g["y"].to_numpy(), g["pred"].to_numpy()).items()},
            "n_slices_per_patient": {"min": int(g["n_slices"].min()),
                                     "max": int(g["n_slices"].max()),
                                     "median": float(g["n_slices"].median())},
        }

    # ---- paired McNemar on patient correctness
    srt = {arm: pat[arm].sort_index() for arm in ARMS}
    ca = (srt["slice_random"]["y"].to_numpy() == srt["slice_random"]["pred"].to_numpy())
    cb = (srt["patient_grouped"]["y"].to_numpy() == srt["patient_grouped"]["pred"].to_numpy())
    only_a = int((ca & ~cb).sum())
    only_b = int((~ca & cb).sum())
    nn = only_a + only_b
    p_exact = min(1.0, 2.0 * sum(comb(nn, k) for k in range(0, min(only_a, only_b) + 1)) / 2.0 ** nn) if nn else 1.0
    mcnemar = {"slice_random_only_right": only_a, "patient_grouped_only_right": only_b,
               "paired_patients": int(len(ca)), "p_exact_two_sided": p_exact}

    # ---- per-patient sufficient statistics for the bootstrap
    subs = srt["slice_random"].index.to_numpy()
    ycls = srt["slice_random"]["y"].to_numpy()
    stats = {}
    for arm in ARMS:
        p_pred = srt[arm]["pred"].to_numpy()
        spred = np.array(CLASSES)[oof[arm].argmax(1)]
        sy = np.array(CLASSES)[y_slice]
        # per patient: n slices, correct slices, and per-class slice totals / correct
        tot = np.zeros((len(subs), 4), dtype=np.int64)
        cor = np.zeros((len(subs), 4), dtype=np.int64)
        pidx = pd.Series(np.arange(len(subs)), index=subs)
        row = pidx.loc[subject].to_numpy()
        for k, c in enumerate(CLASSES):
            m = sy == c
            tot[:, k] = np.bincount(row[m], minlength=len(subs))
            cor[:, k] = np.bincount(row[m & (spred == c)], minlength=len(subs))
        stats[arm] = {"patient_correct": (p_pred == ycls).astype(np.float64),
                      "slice_tot": tot, "slice_cor": cor}
    cls_idx = {c: np.where(ycls == c)[0] for c in CLASSES}

    rng = np.random.default_rng(a.seed)
    keys = ["acc_random", "acc_grouped", "bal_random", "bal_grouped", "acc_gap", "bal_gap",
            "sl_acc_random", "sl_acc_grouped", "sl_bal_random", "sl_bal_grouped",
            "sl_acc_gap", "sl_bal_gap"]
    draws = {k: np.empty(a.draws) for k in keys}
    for d in range(a.draws):
        pick = np.concatenate([rng.choice(v, len(v), replace=True) for v in cls_idx.values()])
        vals = {}
        for arm, tag in (("slice_random", "random"), ("patient_grouped", "grouped")):
            st = stats[arm]
            pc = st["patient_correct"][pick]
            vals["acc_" + tag] = pc.mean()
            vals["bal_" + tag] = np.mean([pc[ycls[pick] == c].mean() for c in CLASSES if (ycls[pick] == c).any()])
            tot = st["slice_tot"][pick].sum(0)
            cor = st["slice_cor"][pick].sum(0)
            vals["sl_acc_" + tag] = cor.sum() / tot.sum()
            present = tot > 0
            vals["sl_bal_" + tag] = float(np.mean(cor[present] / tot[present]))
        vals["acc_gap"] = vals["acc_random"] - vals["acc_grouped"]
        vals["bal_gap"] = vals["bal_random"] - vals["bal_grouped"]
        vals["sl_acc_gap"] = vals["sl_acc_random"] - vals["sl_acc_grouped"]
        vals["sl_bal_gap"] = vals["sl_bal_random"] - vals["sl_bal_grouped"]
        for k in keys:
            draws[k][d] = vals[k]
    boot = {}
    for k in keys:
        v = draws[k]
        boot[k] = {"mean": round(float(v.mean()), 4),
                   "lo2.5": round(float(np.percentile(v, 2.5)), 4),
                   "hi97.5": round(float(np.percentile(v, 97.5)), 4)}
    for k in ("acc_gap", "bal_gap", "sl_acc_gap", "sl_bal_gap"):
        boot[k]["share_le_zero"] = round(float((draws[k] <= 0).mean()), 4)
    boot["note"] = ("patients resampled with replacement within class, the same patients in both "
                    "arms in every draw; balanced accuracy averages recall over classes present "
                    "in the draw; slice-level cells pool the resampled patients' slices; the "
                    "interval is conditional on the two fitted runs")

    maj = {"always_non_demented": {
        "n_patients": int(len(subs)),
        "accuracy": round(float((ycls == "non_demented").mean()), 4),
        "balanced_accuracy": 0.25}}

    inflation = {
        "patient_level_accuracy_points": round(100 * (cells["slice_random"]["patient_level"]["accuracy"]
                                                      - cells["patient_grouped"]["patient_level"]["accuracy"]), 2),
        "patient_level_balanced_points": round(100 * (cells["slice_random"]["patient_level"]["balanced_accuracy"]
                                                      - cells["patient_grouped"]["patient_level"]["balanced_accuracy"]), 2),
        "slice_level_accuracy_points": round(100 * (cells["slice_random"]["slice_level"]["accuracy"]
                                                    - cells["patient_grouped"]["slice_level"]["accuracy"]), 2),
        "slice_level_balanced_points": round(100 * (cells["slice_random"]["slice_level"]["balanced_accuracy"]
                                                    - cells["patient_grouped"]["slice_level"]["balanced_accuracy"]), 2),
    }

    res = {"run": run_id, "checks": checks, "cells": cells,
           "mcnemar": mcnemar, "inflation": inflation, "bootstrap": boot, "majority": maj,
           "recipe": recipe, "fits": fits,
           "probs_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in sorted(state.glob("probs_*.npz"))}}
    (out / "cells.json").write_text(json.dumps(res, indent=1) + "\n")
    (out / "coverage.json").write_text(json.dumps(checks, indent=1) + "\n")
    (out / "bootstrap.json").write_text(json.dumps(boot, indent=1) + "\n")
    for arm in ARMS:
        pat[arm].reset_index().to_csv(out / ("patient_predictions_%s.csv" % arm), index=False,
                                      float_format="%.6f")
    print(json.dumps({"checks": checks, "inflation": inflation, "mcnemar": mcnemar}, indent=1))
    print(json.dumps(boot, indent=1))


if __name__ == "__main__":
    main()

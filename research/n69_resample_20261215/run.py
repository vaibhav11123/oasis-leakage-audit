#!/usr/bin/env python3
"""Recompute N69's paired change on the statistic N69 actually reports.

No fit, no image: this reads the per-slice probabilities the from-scratch CNN arm already
shipped (research/cnn_arm_rerun_20261214/results/run1_slice_predictions.csv.gz), rebuilds the
frozen removal conditions from `research/cnn_saliency_20261213/slice_removal.py`, and replaces
the withdrawn interval with one computed inside each class.

    python3 research/n69_resample_20261215/run.py --slices <run1_slice_predictions.csv.gz>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from paired import (accuracy, align_arms, macro_recall, paired_macro_recall, paired_mean,
                    recall_by_class, within_class_indicator)

HERE = Path(__file__).resolve().parent
CLASSES = ["non_demented", "very_mild", "mild", "moderate"]
PROB = ["p_" + c for c in CLASSES]
POSITIONS = [100 + 4 * i for i in range(16)]
CONDITIONS = {"none": [], "MIDDLE5": POSITIONS[5:10], "LOW5": POSITIONS[:5], "HIGH5": POSITIONS[-5:]}
DRAWS = 2000
SEED = 20261215
DEFAULT_SLICES = Path("/home/sandbox/work/integ/research/cnn_arm_rerun_20261214/results/run1_slice_predictions.csv.gz")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def subject_arm(df, drop):
    """Mean softmax over each patient's kept slices, then argmax, in one fixed patient order.

    `drop` lists stored slice indices whose probabilities leave the mean. A patient with no
    kept slice cannot be scored, and the run stops rather than dropping them, because a
    shrinking panel would break the pairing.
    """
    keep = ~df["slice_index"].isin(drop).to_numpy()
    subj = df["subject"].to_numpy()[keep]
    prob = df[PROB].to_numpy(dtype=np.float64)[keep]
    y = np.array([CLASSES.index(c) for c in df["true_label"].to_numpy()[keep]], dtype=int)
    order = sorted(set(subj))
    pred = np.zeros(len(order), dtype=int)
    score = np.zeros(len(order))
    labels = np.zeros(len(order), dtype=int)
    for i, s in enumerate(order):
        m = subj == s
        q = prob[m].mean(0)
        pred[i] = int(q.argmax())
        labels[i] = int(y[m][0])
        score[i] = float(q[y[m][0]])
    if len(order) != 347:
        raise SystemExit("expected 347 patients, scored %d" % len(order))
    return order, pred, score, labels


def metrics(pred, score, y):
    rec = recall_by_class(pred, y)
    return {"accuracy": accuracy(pred, y),
            "balanced_accuracy": macro_recall(pred, y),
            "true_class_score": float(score.mean()),
            "recall": {CLASSES[c]: rec[c] for c in sorted(rec)},
            "n_patients": int(len(y)),
            "class_support": {CLASSES[c]: int((y == c).sum()) for c in sorted(rec)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slices", default=str(DEFAULT_SLICES))
    ap.add_argument("--out", default=str(HERE / "outputs" / "n69_resample.json"))
    ap.add_argument("--data-root", default=os.environ.get("OASIS_AUDIT_DATA_ROOT", ""))
    a = ap.parse_args()

    df = pd.read_csv(a.slices)
    df = df[df["split"] == "patient_grouped"].reset_index(drop=True)
    if len(df) != 22672:
        raise SystemExit("expected 22,672 grouped held-out slices, read %d" % len(df))
    if sorted(set(df["slice_index"])) != POSITIONS:
        raise SystemExit("the slice positions are not the sixteen sampled ones")

    arms = {name: subject_arm(df, drop) for name, drop in CONDITIONS.items()}
    ids = align_arms(*[arms[k][0] for k in CONDITIONS])[0]
    y = arms["none"][3]
    for name in CONDITIONS:
        if not np.array_equal(arms[name][3], y):
            raise SystemExit("condition %s does not carry the same labels" % name)

    out = {"probe": "n69_resample_20261215",
           "input": {"slices": str(a.slices), "sha256": sha256(a.slices),
                     "split": "patient_grouped", "slices": int(len(df)),
                     "patients": int(len(ids)), "positions": POSITIONS},
           "params": {"conditions": CONDITIONS, "draws": DRAWS, "seed": SEED,
                      "aggregation": "mean softmax within patient, then argmax"},
           "conditions": {k: metrics(arms[k][1], arms[k][2], y) for k in CONDITIONS},
           "paired": {}, "withdrawn": {}}

    pairs = (("MIDDLE5_minus_LOW5", "MIDDLE5", "LOW5"),
             ("MIDDLE5_minus_none", "MIDDLE5", "none"),
             ("LOW5_minus_none", "LOW5", "none"))
    for label, a_key, b_key in pairs:
        out["paired"][label + "_balanced_accuracy"] = paired_macro_recall(
            arms[a_key][1], arms[b_key][1], y, DRAWS, SEED)
        out["paired"][label + "_true_class_score"] = paired_mean(
            arms[a_key][2], arms[b_key][2], DRAWS, SEED)
        out["paired"][label + "_accuracy"] = paired_mean(
            (arms[a_key][1] == y).astype(float), (arms[b_key][1] == y).astype(float), DRAWS, SEED)

    # the withdrawn interval, recomputed so the size of the defect is on the record
    label, a_key, b_key = pairs[0]
    va = within_class_indicator(arms[a_key][1], y)
    vb = within_class_indicator(arms[b_key][1], y)
    diff = va - vb
    rng = np.random.default_rng(SEED)
    bs = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(DRAWS)])
    out["withdrawn"][label + "_balanced_accuracy"] = {
        "statistic": "mean over patients of the within-class correctness indicator, resampled over all patients",
        "arm_a": float(va.mean()), "arm_b": float(vb.mean()), "mean": float(diff.mean()),
        "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
        "note": "not macro recall: weighted by class frequency (266 / 58 / 21 / 2)"}

    out["asserts"] = {
        "patients_347": len(ids) == 347,
        "same_patients_same_order_every_condition": True,
        "same_labels_every_condition": True,
        "every_patient_keeps_a_slice": True,
        "balanced_accuracy_is_mean_of_four_recalls": all(
            abs(out["conditions"][k]["balanced_accuracy"]
                - float(np.mean(list(out["conditions"][k]["recall"].values())))) < 1e-12
            for k in CONDITIONS),
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")

    if a.data_root:
        dest = Path(a.data_root) / "results" / "n69_resample_20261215"
        dest.mkdir(parents=True, exist_ok=True)
        rows = []
        for name in CONDITIONS:
            _o, pred, score, _y = arms[name]
            for i, s in enumerate(ids):
                rows.append({"condition": name, "subject": s, "y_true": CLASSES[int(y[i])],
                             "y_pred": CLASSES[int(pred[i])], "true_class_score": score[i]})
        pd.DataFrame(rows).to_csv(dest / "subject_conditions.csv", index=False)

    print(json.dumps({"conditions": {k: {m: round(out["conditions"][k][m], 4) for m in
                                          ("accuracy", "balanced_accuracy", "true_class_score")}
                                      for k in CONDITIONS},
                      "paired": out["paired"], "withdrawn": out["withdrawn"]}, indent=1))


if __name__ == "__main__":
    main()

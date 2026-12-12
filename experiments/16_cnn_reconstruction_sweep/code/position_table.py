#!/usr/bin/env python3
"""Aggregate accuracy by slice position, from the run archive's per-slice export.

Reads  predictions/run1_slice_predictions.csv.gz   (45,344 rows, held in the run archive)
Writes results/position_curve.csv                  (32 rows: 16 positions x 2 splits)

One row per position and split: how many slices, how many subjects, accuracy, balanced
accuracy over the four classes, and mean confidence. No subject identifier and no
per-slice label leaves this script, so the output is an aggregate in the same class as
the run1 cells the repository already ships.

    python3 position_table.py --slices /path/to/run1_slice_predictions.csv.gz \
        --out results/position_curve.csv
"""
import argparse
import csv

import pandas as pd

CLASSES = ["non_demented", "very_mild", "mild", "moderate"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slices", required=True)
    ap.add_argument("--out", default="results/position_curve.csv")
    args = ap.parse_args()

    d = pd.read_csv(args.slices)
    d["ok"] = (d.pred_label == d.true_label).astype(int)
    d["conf"] = d[["p_non_demented", "p_very_mild", "p_mild", "p_moderate"]].max(axis=1)

    rows = []
    for split, g in d.groupby("split"):
        for pos, h in g.groupby("slice_index"):
            recall = h.groupby("true_label").ok.mean().reindex(CLASSES)
            rows.append({
                "position": int(pos),
                "split": split,
                "slices": len(h),
                "subjects": h.subject.nunique(),
                "accuracy": round(float(h.ok.mean()), 6),
                "balanced_accuracy": round(float(recall.mean()), 6),
                "mean_confidence": round(float(h.conf.mean()), 6),
            })
    rows.sort(key=lambda r: (r["split"], r["position"]))
    with open(args.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {args.out}: {len(rows)} rows, {len(d)} slices, {d.subject.nunique()} subjects")


if __name__ == "__main__":
    main()

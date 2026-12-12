#!/usr/bin/env python3
"""RECONSTRUCTION: the aggregation sensitivity.

This script was written on 2026-12-13 for a result whose original code was never
delivered. It is not the code that produced the number in the document. It prints
the document's number and its own number side by side.

The result it reconstructs, from RESULTS_TO_CODE.md:

    The toolbox: attribution, aggregation and ranking
    attribution mass 0.089 to 0.108; aggregation rules 0.744 to 0.764

Only the aggregation half is in this script. The attribution half needs the images
and the run's own per-slice attribution, neither of which is held, and it stays in
the row as a rebuild target.

What the row said about it: "the aggregation sensitivity is a fit on the delivered
scores and no script was written for it". That is what this is. The delivered
per-slice export is the linear arm's (see docs/withheld.md and the row for Table 1),
so every number here is a linear-arm number and is labelled as one.

The question: how much does the rule that turns 61 per-slice probability vectors
into one per-subject decision move the subject-level score? The audit's own
convention, stated in docs/input-schema.md and enforced in
experiments/01_four_cells/metrics.py, is to average the probabilities and take the
argmax. Four other rules a practitioner might equally have chosen are applied to the
same scores on the same folds, with no refitting and no resampling.

Input: $OASIS_AUDIT_DATA_ROOT/predictions/slice_predictions.csv, sha256
777f0d56f43276530f59df58e5cc8072229541bd426201a0bf3176afe1513586, 172,874 rows,
86,437 slices in each of two splits, 347 subjects.

Run:

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/recon_aggregation.py

No tuning. If a rule disagrees with the document's range, the disagreement is the
result and is printed as one.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys

import numpy as np
import pandas as pd

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
PROB = tuple(f"p_{c}" for c in CLASSES)
EXPORT_SHA256 = "777f0d56f43276530f59df58e5cc8072229541bd426201a0bf3176afe1513586"
SPLITS = ("slice_random", "patient_grouped")

# The five rules, named by what they do to the slice rows of one subject. The first
# is the audit's own convention; the other four are the choices a reader would make
# without thinking about it, which is the point of the sensitivity.
RULES = (
    ("mean probability", "average the 61 probability vectors, take the argmax"),
    ("majority vote", "argmax each slice, take the most frequent label"),
    ("mean one-hot", "argmax each slice, average the one-hot vectors, take the argmax"),
    ("median probability", "take the per-class median probability, then the argmax"),
    ("most confident slice", "take the label of the single most confident slice"),
)


def data_root(*parts):
    base = os.environ.get("OASIS_AUDIT_DATA_ROOT") or os.path.expanduser("~/oasis-audit-data")
    return os.path.join(base, *parts)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def balanced_accuracy(y, yhat):
    """Per-class recall averaged over the classes present in y_true.

    Same definition as experiments/01_four_cells/metrics.py: a class with two
    members and zero recall still enters the mean, which is what makes the
    balanced-accuracy column honest on this four-class problem.
    """
    present = [c for c in CLASSES if (y == c).any()]
    return float(np.mean([(yhat[y == c] == c).mean() for c in present]))


def aggregate(group, rule):
    probs = group[list(PROB)].to_numpy(dtype=float)
    labels = np.array([CLASSES.index(c) for c in group["y_pred"]], dtype=int)
    if rule == "mean probability":
        k = int(np.argmax(probs.mean(axis=0)))
    elif rule == "majority vote":
        k = int(np.argmax(np.bincount(labels, minlength=len(CLASSES))))
    elif rule == "mean one-hot":
        onehot = np.zeros_like(probs)
        onehot[np.arange(len(group)), labels] = 1.0
        k = int(np.argmax(onehot.mean(axis=0)))
    elif rule == "median probability":
        k = int(np.argmax(np.median(probs, axis=0)))
    elif rule == "most confident slice":
        k = int(labels[int(np.argmax(probs.max(axis=1)))])
    else:
        raise ValueError(rule)
    return CLASSES[k]


def subject_table(df, rule):
    rows = []
    for (split, subject), group in df.groupby(["split", "subject_id"], sort=False):
        rows.append((split, subject, group["y_true"].iloc[0], aggregate(group, rule)))
    return pd.DataFrame(rows, columns=["split", "subject_id", "y_true", "y_pred"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slices", default=data_root("predictions", "slice_predictions.csv"),
                    help="per-slice prediction export (default: under the data root)")
    ap.add_argument("--out", default=None, help="optional CSV path for the per-rule table")
    args = ap.parse_args()

    if not os.path.isfile(args.slices):
        print(f"input not found: {args.slices}")
        print("Set OASIS_AUDIT_DATA_ROOT or pass --slices. This script needs the delivered")
        print("per-slice prediction export and nothing else.")
        return 2

    digest = sha256(args.slices)
    print(f"slice export: {args.slices}")
    print(f"sha256 {digest}" + ("" if digest == EXPORT_SHA256 else f"  (expected {EXPORT_SHA256})"))

    df = pd.read_csv(args.slices)
    print(f"rows {len(df)}, subjects {df['subject_id'].nunique()}, "
          f"models {sorted(df['model'].unique())}")
    constant = df.groupby("subject_id")["y_true"].nunique()
    if int(constant.max()) != 1:
        print("subject labels are not constant across their slices; refusing to aggregate")
        return 1

    results = {}
    for rule, _ in RULES:
        table = subject_table(df, rule)
        row = {}
        for split in SPLITS:
            part = table[table["split"] == split]
            y = part["y_true"].to_numpy()
            yhat = part["y_pred"].to_numpy()
            row[(split, "accuracy")] = float((y == yhat).mean())
            row[(split, "balanced accuracy")] = balanced_accuracy(y, yhat)
        results[rule] = row

    print()
    print("the audit's own rule, against the four cells the document prints for the linear arm")
    own = results["mean probability"]
    checks = (
        ("slice-random accuracy", own[("slice_random", "accuracy")], 0.8588),
        ("slice-random balanced accuracy", own[("slice_random", "balanced accuracy")], 0.6056),
        ("grouped accuracy", own[("patient_grouped", "accuracy")], 0.7550),
        ("grouped balanced accuracy", own[("patient_grouped", "balanced accuracy")], 0.2766),
    )
    for name, got, doc in checks:
        print(f"  {name:32s} document {doc:.4f}  reconstruction {got:.4f}  "
              f"{'exact' if abs(got - doc) < 5e-5 else f'differs {got - doc:+.4f}'}")

    print()
    print("every rule, both splits, subject level")
    header = f"  {'rule':22s} {'slice-random':>24s} {'patient-grouped':>24s}"
    print(header)
    print(f"  {'':22s} {'accuracy':>11s} {'bal. acc.':>12s} {'accuracy':>11s} {'bal. acc.':>12s}")
    for rule, _ in RULES:
        r = results[rule]
        print(f"  {rule:22s} {r[('slice_random', 'accuracy')]:11.4f} "
              f"{r[('slice_random', 'balanced accuracy')]:12.4f} "
              f"{r[('patient_grouped', 'accuracy')]:11.4f} "
              f"{r[('patient_grouped', 'balanced accuracy')]:12.4f}")

    grouped = [results[r][("patient_grouped", "accuracy")] for r, _ in RULES]
    grouped_ba = [results[r][("patient_grouped", "balanced accuracy")] for r, _ in RULES]
    rand = [results[r][("slice_random", "accuracy")] for r, _ in RULES]
    rand_ba = [results[r][("slice_random", "balanced accuracy")] for r, _ in RULES]

    print()
    print("document against reconstruction")
    print("  document:        aggregation rules 0.744 to 0.764")
    print(f"  reconstruction:  {min(grouped):.4f} to {max(grouped):.4f} "
          f"(patient-grouped accuracy, five rules)")
    print(f"  spread:          {100 * (max(grouped) - min(grouped)):.1f} points of accuracy")
    print()
    print("what the same five rules do to the other three columns, which the document does not state")
    print(f"  slice-random accuracy        {min(rand):.4f} to {max(rand):.4f} "
          f"({100 * (max(rand) - min(rand)):.1f} points)")
    print(f"  slice-random balanced acc.   {min(rand_ba):.4f} to {max(rand_ba):.4f} "
          f"({100 * (max(rand_ba) - min(rand_ba)):.1f} points)")
    print(f"  grouped balanced accuracy    {min(grouped_ba):.4f} to {max(grouped_ba):.4f} "
          f"({100 * (max(grouped_ba) - min(grouped_ba)):.1f} points)")

    if args.out:
        pd.DataFrame([{"rule": r, "split": s, "metric": m, "value": results[r][(s, m)]}
                      for r, _ in RULES for s in SPLITS for m in ("accuracy", "balanced accuracy")]
                     ).to_csv(args.out, index=False)
        print(f"  per-rule table written to {args.out}")

    print()
    print("Read the range as the width of a choice nobody records: the audit's rule sits inside")
    print("it, and the balanced-accuracy columns move further than the accuracy columns do.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

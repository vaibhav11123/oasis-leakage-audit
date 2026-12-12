#!/usr/bin/env python3
"""The accuracy curve at all 61 slice positions, both splits, from the delivered export.

Written 2026-12-13 to put the position axis on the finest grid the export supports, and to
produce the table section 7 names: results/slice_position.csv, 61 rows, one per position,
with both splits beside each other.

Two levels are in the file, and they are not interchangeable:

* slice level, one row per slice: accuracy_slice_random, accuracy_patient_grouped and the
  balanced accuracies beside them. This is the figure's own reading.
* subject level, one row per subject under the audit's rule, mean of per-slice
  probabilities then argmax: accuracy_subject_slice_random and
  accuracy_subject_patient_grouped. Section 7's paired difference is the mean over the
  same 347 subjects of the per-subject correctness difference, which equals the
  difference of these two columns, and it is NOT the difference of the slice-level
  columns. Subtracting the slice-level pair gives +0.048 at position 160; the subject
  pair gives +0.055, which is the number the document quotes.

paired_difference, ci_low and ci_high are that subject-level paired difference and its
95 per cent interval, from a paired bootstrap over the 347 subjects, 2,000 draws, seed
20261212, drawn once in ascending position order. The companion note
results/slice_position.NOTES.md states the statistic for a reader who opens the CSV alone.

The published figure on docs/pages/task2-slice-position.md is a different arm: it is the
CNN reconstruction sweep's curve at 16 sampled positions, drawn by
experiments/16_cnn_reconstruction_sweep/code/fig_pos.py from that experiment's own
results/position_curve.csv (45,344 rows in the run archive, every fourth slice). The
export this script reads is the linear arm's, 86,437 slices per split at all 61
positions, so the two are not the same curve and this file does not replace that figure.

Reads $OASIS_AUDIT_DATA_ROOT/predictions/slice_predictions.csv, sha256
777f0d56f43276530f59df58e5cc8072229541bd426201a0bf3176afe1513586.

    python3 experiments/21_reconstructions/position_curve_61.py --out results/slice_position.csv
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys

import numpy as np
import pandas as pd

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
PROB = tuple("p_" + c for c in CLASSES)
EXPORT_SHA256 = "777f0d56f43276530f59df58e5cc8072229541bd426201a0bf3176afe1513586"
SPLITS = ("slice_random", "patient_grouped")
DRAWS = 2000
SEED = 20261212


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
    present = [c for c in CLASSES if (y == c).any()]
    return float(np.mean([(yhat[y == c] == c).mean() for c in present])) if present else float("nan")


def subject_correct(part):
    """One correctness value per subject: mean of its slice probabilities, then argmax."""
    mean = part.groupby(["subject_id", "y_true"])[list(PROB)].mean().reset_index()
    predicted = np.array([CLASSES[i] for i in mean[list(PROB)].to_numpy().argmax(axis=1)])
    return pd.Series((predicted == mean["y_true"].to_numpy()).astype(float), index=mean["subject_id"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slices", default=data_root("predictions", "slice_predictions.csv"))
    ap.add_argument("--out", default="results/slice_position.csv")
    ap.add_argument("--long", default=None, help="optional second file, one row per split and position")
    args = ap.parse_args()

    if not os.path.isfile(args.slices):
        print(f"input not found: {args.slices}")
        print("Set OASIS_AUDIT_DATA_ROOT or pass --slices.")
        return 2
    digest = sha256(args.slices)
    print(f"slice export: {args.slices}")
    print(f"sha256 {digest}" + ("" if digest == EXPORT_SHA256 else f"  (expected {EXPORT_SHA256})"))

    df = pd.read_csv(args.slices)
    df["position"] = df["slice_key"].str.split("|").str[2].astype(int)
    rng = np.random.default_rng(SEED)

    rows, long_rows = [], []
    for position in sorted(df["position"].unique()):
        block = df[df.position == position]
        row = {"position": int(position)}
        correct = {}
        for split in SPLITS:
            part = block[block.split == split]
            y = part["y_true"].to_numpy()
            yhat = part["y_pred"].to_numpy()
            row[f"slices_{split}"] = int(len(part))
            row[f"subjects_{split}"] = int(part["subject_id"].nunique())
            row[f"accuracy_{split}"] = float((y == yhat).mean())
            row[f"balanced_accuracy_{split}"] = balanced_accuracy(y, yhat)
            row[f"mean_confidence_{split}"] = float(part[list(PROB)].max(axis=1).mean())
            correct[split] = subject_correct(part)
            long_rows.append({"split": split, "position": int(position),
                              "slices": int(len(part)), "subjects": int(part["subject_id"].nunique()),
                              "accuracy": row[f"accuracy_{split}"],
                              "balanced_accuracy": row[f"balanced_accuracy_{split}"],
                              "mean_confidence": row[f"mean_confidence_{split}"]})
        # subject level, the reading section 7 quotes
        common = correct["slice_random"].index.intersection(correct["patient_grouped"].index)
        a = correct["slice_random"][common].to_numpy()
        b = correct["patient_grouped"][common].to_numpy()
        row["accuracy_subject_slice_random"] = float(a.mean())
        row["accuracy_subject_patient_grouped"] = float(b.mean())
        row["subjects_paired"] = int(len(common))
        d = a - b
        draws = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(DRAWS)])
        row["paired_difference"] = float(d.mean())
        row["ci_low"], row["ci_high"] = (float(v) for v in np.percentile(draws, [2.5, 97.5]))
        rows.append(row)

    table = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    table.to_csv(args.out, index=False)
    print(f"wrote {args.out}: {len(table)} rows, {table.position.nunique()} positions, both splits")
    if args.long:
        pd.DataFrame(long_rows).to_csv(args.long, index=False)
        print(f"wrote {args.long}: {len(long_rows)} rows in long form")

    print()
    print("the paired difference, subject level under mean-of-softmax")
    low = table.loc[table.ci_low.idxmin()]
    print(f"  runs {table.paired_difference.min():+.4f} at position {int(table.loc[table.paired_difference.idxmin(), 'position'])} "
          f"to {table.paired_difference.max():+.4f} at position {int(table.loc[table.paired_difference.idxmax(), 'position'])}")
    print(f"  smallest lower bound {low.ci_low:+.4f} at position {int(low.position)}; "
          f"positions whose interval excludes zero: {int((table.ci_low > 0).sum())} of {len(table)}")
    print(f"  the slice-level columns would give "
          f"{table.loc[table.position == 160, 'accuracy_slice_random'].iat[0] - table.loc[table.position == 160, 'accuracy_patient_grouped'].iat[0]:+.4f} "
          f"at 160, which is a different quantity and is labelled as one")

    print()
    print("the finer grid, against the 16-position curve the page publishes")
    for split in SPLITS:
        part = table.set_index("position")
        grid = part.loc[[p for p in part.index if p % 4 == 0]]
        early = part[part.index < 108][f"accuracy_{split}"].mean()
        middle = part[(part.index >= 115) & (part.index <= 152)][f"accuracy_{split}"].mean()
        print(f"  {split:15s} 61 positions {part[f'accuracy_{split}'].min():.4f} to "
              f"{part[f'accuracy_{split}'].max():.4f} (peak {int(part[f'accuracy_{split}'].idxmax())}); "
              f"16-position grid {grid[f'accuracy_{split}'].min():.4f} to "
              f"{grid[f'accuracy_{split}'].max():.4f} (peak {int(grid[f'accuracy_{split}'].idxmax())})")
        print(f"  {'':15s} first eight positions mean {early:.4f}, 115 to 152 mean {middle:.4f}, "
              f"gap {middle - early:+.4f}")

    print()
    print("This is the linear arm. The page's figure is the CNN reconstruction sweep's curve at")
    print("16 positions and is not replaced by this table.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

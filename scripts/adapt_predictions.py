#!/usr/bin/env python3
"""Convert a wide subject-score export into the canonical long predictions file.

The export we were handed is one row per subject with a probability block per
readout (`p_<class>_<readout>`) and no `split` column. The pipeline wants one row
per subject per model per split. This adapter does that conversion and refuses
anything it cannot verify, rather than guessing.

What it checks before writing:
  * subject_id unique, class values inside the four CDR names
  * each readout's four probabilities sum to 1 (tolerance 1e-3)
  * a fold column exists, either in the scores or in a separate fold file, and if
    both exist they agree on every subject
  * the fold file has no subject in two folds

What it does not do: invent a second arm. If the export carries one probability
set per readout, it is one split, and --split-label names it. A second arm needs a
second export.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
PAT = re.compile(r"^p_(non_demented|very_mild|mild|moderate)_(.+)$")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", required=True)
    ap.add_argument("--folds", default=None)
    ap.add_argument("--split-label", default="patient_grouped",
                    choices=["patient_grouped", "slice_random"])
    ap.add_argument("--out", default="data/predictions/subject_predictions.csv")
    ap.add_argument("--provenance-out", default="provenance/predictions_adapter.json")
    ap.add_argument("--rename", nargs="*", default=[],
                    metavar="OLD=NEW",
                    help="map an export readout label onto the name used in "
                         "claims/claim_table.csv, e.g. linear=linear-16x16")
    args = ap.parse_args()

    scores_path = Path(args.scores)
    df = pd.read_csv(scores_path)
    if "subject_id" not in df.columns or "class" not in df.columns:
        sys.exit("scores file needs subject_id and class columns")

    readouts = sorted({m.group(2) for c in df.columns if (m := PAT.match(c))})
    if not readouts:
        sys.exit("no p_<class>_<readout> columns found; cannot infer the readout layout")
    for r in readouts:
        missing = [f"p_{c}_{r}" for c in CLASSES if f"p_{c}_{r}" not in df.columns]
        if missing:
            sys.exit(f"readout {r!r} is missing columns: {missing}")

    if df["subject_id"].duplicated().any():
        sys.exit("subject_id is not unique in the scores file")
    bad = set(df["class"]) - set(CLASSES)
    if bad:
        sys.exit(f"unknown class labels: {sorted(bad)}")

    # Fold: from the scores file, or joined from the fold file, and cross-checked.
    join_note = "fold taken from the scores file"
    if "fold" in df.columns:
        fold = df[["subject_id", "fold"]].copy()
        if args.folds:
            other = pd.read_csv(args.folds)
            chk = fold.merge(other, on="subject_id", suffixes=("", "_file"))
            if len(chk) != len(fold):
                sys.exit("fold file does not cover every subject in the scores file")
            if not (chk["fold"] == chk["fold_file"]).all():
                sys.exit("fold file disagrees with the fold column in the scores file")
            join_note = ("fold present in both files and identical on all "
                         f"{len(chk)} subjects; joined on subject_id")
    else:
        if not args.folds:
            sys.exit("no fold column in the scores file and no --folds given")
        other = pd.read_csv(args.folds)
        fold = other[["subject_id", "fold"]]
        if len(fold.merge(df[["subject_id"]], on="subject_id")) != len(df):
            sys.exit("fold file does not cover every subject in the scores file")
        join_note = f"fold joined from {Path(args.folds).name} on subject_id"

    per_fold = fold["fold"].value_counts().sort_index().to_dict()
    straddle = 0
    for f in sorted(fold["fold"].unique()):
        straddle = max(straddle, len(set(fold.loc[fold["fold"] == f, "subject_id"])))
    if fold["subject_id"].duplicated().any():
        sys.exit("a subject appears more than once in the fold assignment")

    rename = {}
    for pair in args.rename:
        if "=" not in pair:
            sys.exit(f"--rename wants OLD=NEW, got {pair!r}")
        a, b = pair.split("=", 1)
        rename[a] = b

    out = []
    sums = {}
    for r in readouts:
        P = df[[f"p_{c}_{r}" for c in CLASSES]].to_numpy(dtype=float)
        s = P.sum(axis=1)
        sums[r] = (float(s.min()), float(s.max()))
        if np.abs(s - 1).max() > 1e-3:
            sys.exit(f"readout {r!r} probabilities do not sum to 1 (max deviation "
                     f"{np.abs(s - 1).max():.2e})")
        block = pd.DataFrame({
            "subject_id": df["subject_id"],
            "model": rename.get(r, r),
            "split": args.split_label,
            "fold": fold.set_index("subject_id").loc[df["subject_id"], "fold"].to_numpy(),
            "y_true": df["class"],
            "y_pred": [CLASSES[i] for i in P.argmax(axis=1)],
        })
        for i, c in enumerate(CLASSES):
            block[f"p_{c}"] = P[:, i]
        out.append(block)
    long = pd.concat(out, ignore_index=True)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    long.to_csv(out_path, index=False)

    rec = {
        "result_id": "predictions_adapter",
        "command": "python3 scripts/adapt_predictions.py --scores {} --folds {} "
                   "--split-label {}".format(args.scores, args.folds, args.split_label),
        "seed": None,
        "script_version": "adapt_predictions.py",
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "inputs": {str(scores_path): sha256(scores_path)},
        "outputs": {str(out_path): sha256(out_path)},
        "readouts": readouts,
        "model_name_map": {r: rename.get(r, r) for r in readouts},
        "split_label": args.split_label,
        "subjects": int(df["subject_id"].nunique()),
        "rows_out": int(len(long)),
        "class_counts": {k: int(v) for k, v in df["class"].value_counts().items()},
        "fold_counts": {str(k): int(v) for k, v in per_fold.items()},
        "fold_join": join_note,
        "prob_row_sum_range": {k: [round(v[0], 6), round(v[1], 6)] for k, v in sums.items()},
        "dropped_columns": [c for c in df.columns if c.startswith("p_impaired") or c.startswith("n_slices")],
        "note": ("One probability block per readout means one arm. No second split is "
                 "invented; --split-label records which arm these scores are. "
                 "p_impaired_* is a binary head that duplicates 1 - p_non_demented and "
                 "is dropped; n_slices_* is carried nowhere because it is not a "
                 "prediction."),
    }
    if args.folds:
        rec["inputs"][str(Path(args.folds))] = sha256(Path(args.folds))
    Path(args.provenance_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.provenance_out).write_text(json.dumps(rec, indent=2) + "\n")

    print(f"readouts: {readouts}")
    print(f"subjects: {df['subject_id'].nunique()}  rows out: {len(long)}  "
          f"split label: {args.split_label}")
    print(f"folds: {per_fold}")
    print(f"fold join: {join_note}")
    print(f"prob row sums: {rec['prob_row_sum_range']}")
    print(f"wrote {out_path} and {args.provenance_out}")


if __name__ == "__main__":
    main()

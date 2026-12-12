#!/usr/bin/env python3
"""Slice-level predictions -> subject-level predictions, plus a canonical slice file.

The aggregation rule is the one the write-up states: mean of the per-slice softmax
within subject, then argmax. It is a choice, not a law, so it lives here in one
place with its provenance rather than inside a notebook.

Input : partition,subject,...,true_label,pred_label,p_<class> x4   (one row per slice)
Output: data/predictions/subject_from_slices.csv   (one row per subject per split)
        data/predictions/slice_predictions.csv     (canonical slice rows)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
PROB = [f"p_{c}" for c in CLASSES]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--slices", required=True)
    ap.add_argument("--model", required=True, help="label for the readout, e.g. linear-16x16")
    ap.add_argument("--out-subject", default="data/predictions/subject_from_slices.csv")
    ap.add_argument("--out-slices", default="data/predictions/slice_predictions.csv")
    ap.add_argument("--provenance-out", default="provenance/slice_aggregation.json")
    args = ap.parse_args()

    path = Path(args.slices)
    if not path.is_file():
        sys.exit(f"missing input: {path}; see REPRODUCE.md, step 2")
    df = pd.read_csv(path)
    # Two schemas reach this script: the delivered Kaggle export (partition, subject,
    # true_label, pred_label) and this repository's own canonical slice file (split,
    # subject_id, y_true, y_pred, model). Accept either, so the pipeline can read what it
    # writes; the canonical names are used downstream.
    alias = {"split": "partition", "subject_id": "subject", "y_true": "true_label",
             "y_pred": "pred_label"}
    df = df.rename(columns={k: v for k, v in alias.items() if k in df.columns and v not in df.columns})
    need = {"partition", "subject", "true_label", "pred_label", *PROB}
    missing = need - set(df.columns)
    if missing:
        sys.exit(f"slice file is missing columns: {sorted(missing)}")

    bad = set(df["partition"]) - {"slice_random", "patient_grouped"}
    if bad:
        sys.exit(f"unknown partition labels: {sorted(bad)}")
    bad = set(df["true_label"]) - set(CLASSES)
    if bad:
        sys.exit(f"unknown true labels: {sorted(bad)}")

    s = df[PROB].to_numpy(dtype=float).sum(axis=1)
    if np.abs(s - 1).max() > 1e-3:
        sys.exit(f"slice probabilities do not sum to 1 (max deviation {np.abs(s-1).max():.2e})")

    argmax = np.array(CLASSES)[df[PROB].to_numpy().argmax(axis=1)]
    agree = float((argmax == df["pred_label"].to_numpy()).mean())
    if agree < 1.0:
        print(f"note: pred_label equals argmax on {agree:.4f} of slices")

    # Canonical slice rows: keep the subject and the slice identity, drop the rest.
    keep = ["partition", "subject", "true_label", "pred_label", *PROB]
    if {"session", "series", "slice_index"} <= set(df.columns):
        df = df.assign(slice_key=(df["session"].astype(str) + "|" + df["series"].astype(str)
                                  + "|" + df["slice_index"].astype(str)))
    # A file that already carries slice_key keeps it: dropping it would break the
    # position analysis downstream, which is the one thing the key is for.
    if "slice_key" in df.columns:
        keep.append("slice_key")
    sl = df[keep].rename(columns={"partition": "split", "subject": "subject_id",
                                  "true_label": "y_true", "pred_label": "y_pred"})
    sl.insert(1, "model", args.model)
    out_slices = Path(args.out_slices)
    out_slices.parent.mkdir(parents=True, exist_ok=True)
    sl.to_csv(out_slices, index=False)

    # Subject level: mean softmax within subject, then argmax.
    agg = (df.groupby(["partition", "subject"])
             .agg({**{c: "mean" for c in PROB}, "true_label": "first",
                   "pred_label": "size"})
             .rename(columns={"pred_label": "n_slices"}).reset_index())
    agg["y_pred"] = np.array(CLASSES)[agg[PROB].to_numpy().argmax(axis=1)]
    sub = agg.rename(columns={"partition": "split", "subject": "subject_id",
                              "true_label": "y_true"})
    sub.insert(1, "model", args.model)
    cols = ["subject_id", "model", "split", "y_true", "y_pred", "n_slices", *PROB]
    sub = sub[cols]
    out_sub = Path(args.out_subject)
    out_sub.parent.mkdir(parents=True, exist_ok=True)
    sub.to_csv(out_sub, index=False)

    rec = {
        "result_id": "slice_aggregation",
        "command": f"python3 scripts/aggregate_slices.py --slices {args.slices} --model {args.model}",
        "seed": None,
        "script_version": "aggregate_slices.py",
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "inputs": {str(path): sha256(path)},
        "outputs": {str(out_sub): sha256(out_sub), str(out_slices): sha256(out_slices)},
        "model": args.model,
        "aggregation": "mean of per-slice softmax within subject, then argmax",
        "slice_rows": int(len(sl)),
        "subject_rows": int(len(sub)),
        "partitions": {k: int(v) for k, v in df["partition"].value_counts().items()},
        "subjects_per_partition": {k: int(v) for k, v in
                                   df.groupby("partition")["subject"].nunique().items()},
        "pred_label_equals_argmax": round(agree, 6),
    }
    Path(args.provenance_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.provenance_out).write_text(json.dumps(rec, indent=2) + "\n")
    print(f"slice rows {len(sl)}  subject rows {len(sub)}")
    print(sub.groupby("split").size().to_dict())
    print(f"wrote {out_sub} and {out_slices}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build both splits from an image manifest, and print the realised patient overlap.

A leak-free claim is only checkable if the split is a file, so this writes one.
The naive image-level split is kept rather than removed: its overlap is the object
of measurement, not a bug to be tidied away.

Input : images.csv with columns path,class,subject,series,slice
Output: splits/folds_patient_grouped.csv, splits/folds_slice_random.csv,
        and the overlap counts on stdout
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="data/images.csv")
    ap.add_argument("--out", default="splits")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=20261212)
    args = ap.parse_args()

    path = Path(args.manifest)
    if not path.exists():
        sys.exit(f"missing input: {path}\nSee docs/imported/data-inputs.md; the manifest is not shipped.")
    df = pd.read_csv(path)
    for col in ("path", "class", "subject"):
        if col not in df.columns:
            sys.exit(f"manifest is missing column {col!r}")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    # Patient-grouped: assign subjects, stratified by class, so no subject straddles a fold.
    subjects = df.drop_duplicates("subject")[["subject", "class"]]
    assign = {}
    for cls, grp in subjects.groupby("class"):
        ids = grp["subject"].to_numpy()
        rng.shuffle(ids)
        for i, s in enumerate(ids):
            assign[s] = i % args.folds
    grouped = df.copy()
    grouped["fold"] = grouped["subject"].map(assign)
    grouped[["path", "class", "subject", "fold"]].to_csv(
        out / "folds_patient_grouped.csv", index=False)

    # Image-level: the naive default, kept as the object of measurement.
    naive = df.copy()
    naive["fold"] = rng.integers(0, args.folds, len(naive))
    naive[["path", "class", "subject", "fold"]].to_csv(
        out / "folds_slice_random.csv", index=False)

    def overlap(frame):
        worst = 0
        for f in range(args.folds):
            test = set(frame.loc[frame["fold"] == f, "subject"])
            train = set(frame.loc[frame["fold"] != f, "subject"])
            worst = max(worst, len(test & train))
        return worst

    print(f"subjects: {df['subject'].nunique()}  slices: {len(df)}  folds: {args.folds}")
    print(f"patient-grouped: max subjects shared between a fold and its training set = {overlap(grouped)}")
    print(f"slice-random:    max subjects shared between a fold and its training set = {overlap(naive)}")
    print(f"wrote {out}/folds_patient_grouped.csv and {out}/folds_slice_random.csv")


if __name__ == "__main__":
    main()

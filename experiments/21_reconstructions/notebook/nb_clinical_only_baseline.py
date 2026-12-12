#!/usr/bin/env python3
"""RECONSTRUCTION (notebook): the clinical-only baseline at n=60.

Written 2026-12-13 for a result whose original code was never delivered. It is a
re-implementation, not the code that ran.

The result it reconstructs, from RESULTS_TO_CODE.md:

    The clinical-only baseline, and the framing it forces
    image 0.545 against clinical 0.562 at n=60

The cohort rule is not in any document I hold. This script therefore states its own
and prints it: the first 60 subjects, in identifier order, that have both an image
measurement (at least one slice in the tree) and a clinical measurement (age, MMSE and
education all present in the clinical mirror). That is the reading the task gave:
subjects with both, and the count fixed at 60.

Two arms, binary (non-demented against impaired), grouped cross-validation by subject
so a person cannot sit on both sides:

    clinical   age, sex, education, SES, MMSE, nWBV, eTIV
    image      mean 16x16 grayscale slice, standardised

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/nb_clinical_only_baseline.py
"""
from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.preprocessing import StandardScaler

import notebook_common as C

DOC = {"image": 0.545, "clinical": 0.562}
N_SUBJECTS = 60


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", default=None)
    ap.add_argument("--size", type=int, default=16)
    ap.add_argument("--every", type=int, default=8)
    ap.add_argument("--n", type=int, default=N_SUBJECTS)
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--out", default="clinical_only_baseline.json")
    args = ap.parse_args()

    clinical_path = C.data_root("oasis_release", "oasis_cross-sectional.csv")
    if not os.path.isfile(clinical_path):
        print(f"input not found: {clinical_path}")
        print("This script needs the public-mirror clinical table as well as the images.")
        return 2

    cl = pd.read_csv(clinical_path)
    cl["subject"] = cl["ID"].str.extract(r"^(OAS1_\d+)")
    cl["session"] = cl["ID"].str.extract(r"_(MR\d)$")
    cl = cl.sort_values(["subject", "session"]).drop_duplicates("subject", keep="first")
    cl = cl.rename(columns={"Age": "age", "M/F": "sex", "Educ": "educ", "SES": "ses",
                            "MMSE": "mmse", "nWBV": "nwbv", "eTIV": "etiv"})
    cl["impaired"] = (pd.to_numeric(cl["CDR"], errors="coerce") > 0).astype(int)
    has_clinical = cl[["age", "mmse", "educ"]].notna().all(axis=1) & cl["CDR"].notna()
    clinical = cl[has_clinical].copy()
    print(f"subjects with age, MMSE, education and a CDR: {len(clinical)}")

    frame = C.index_images(C.resolve_images_dir(args.images), every=args.every)
    image_subjects = set(frame["subject"])
    both = clinical[clinical["subject"].isin(image_subjects)].sort_values("subject")
    print(f"subjects with both an image measurement and a clinical measurement: {len(both)}")
    cohort = both.head(args.n).copy()
    if len(cohort) < args.n:
        print(f"only {len(cohort)} subjects qualify; running on those and saying so")
    print(f"cohort: {len(cohort)} subjects, {int(cohort['impaired'].sum())} impaired, "
          f"ages {int(cohort['age'].min())} to {int(cohort['age'].max())}")

    subjects = list(cohort["subject"])
    part = frame[frame["subject"].isin(subjects)].copy()
    pixels = C.pixel_features(part, size=args.size)
    per_subject_pixels = pd.DataFrame(pixels).groupby(part["subject"].to_numpy()).mean()
    per_subject_pixels = per_subject_pixels.loc[subjects]

    X_image = StandardScaler().fit_transform(per_subject_pixels.to_numpy())
    X_clinical = cohort[["age", "educ", "ses", "mmse", "nwbv", "etiv"]].to_numpy(dtype=float)
    X_clinical = np.nan_to_num(X_clinical, nan=np.nanmedian(X_clinical, axis=0))
    X_clinical = StandardScaler().fit_transform(X_clinical)
    y = cohort["impaired"].to_numpy()
    groups = cohort["subject"].to_numpy()

    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=args.seed)
    out = {}
    for name, X in (("image", X_image), ("clinical", X_clinical)):
        model = LogisticRegression(max_iter=2000, random_state=args.seed)
        pred = cross_val_predict(model, X, y, cv=folds, groups=groups)
        acc = C.accuracy(y, pred)
        out[name] = {"accuracy": acc, "predicted_impaired": int(pred.sum())}
        print(f"  {name:9s} cross-validated accuracy {acc:.4f} "
              f"(predicted impaired {int(pred.sum())} of {len(y)})")

    print()
    print("document against reconstruction")
    print(f"  document:        image {DOC['image']:.3f} against clinical {DOC['clinical']:.3f} at n={N_SUBJECTS}")
    print(f"  reconstruction:  image {out['image']['accuracy']:.3f} against clinical "
          f"{out['clinical']['accuracy']:.3f} at n={len(cohort)}")
    gap = out["clinical"]["accuracy"] - out["image"]["accuracy"]
    print(f"  gap:             clinical minus image {gap:+.4f} here, "
          f"{DOC['clinical'] - DOC['image']:+.4f} in the document")
    print("  verdict:         the cohort rule is this script's reading, not the document's, and")
    print("                   at this n a five-fold split moves the accuracy by several points.")
    C.write_json(args.out, {"n_subjects": len(cohort), "arms": out, "document": DOC})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

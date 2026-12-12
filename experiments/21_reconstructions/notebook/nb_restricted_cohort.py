#!/usr/bin/env python3
"""RECONSTRUCTION (notebook): the restricted cohort.

Written 2026-12-13 for a result whose original code was never delivered. It is a
re-implementation on a different feature instrument, not the code that ran.

The result it reconstructs, from RESULTS_TO_CODE.md:

    The restricted cohort
    leakage stronger, performance argument gone

The document's own words in docs/withheld.md: the rerun "is done, on the 22,672-slice
quarter sample", its numbers are not in the delivered exports, and the magnitude
hypothesis failed its own pre-registered test, so the restriction is owed no magnitude
prediction in either direction. The row's number is a direction, not a value.

Two definitions the document does not give, made here and stated here:

* "quarter sample" is read as every fourth slice of the export, which is the sampling
  the CNN arm used and the only quarter in the tree's own record.
* "restricted cohort" is read as the subjects who carry a documented CDR in the
  clinical table, against the full 347 who have a label in the export. The restriction
  the paper describes removes the never-assessed people, and that is the only
  restriction the clinical table can express.

Both readings are printed beside the full-cohort result, so a reader can see what the
restriction did rather than take it on trust.

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/nb_restricted_cohort.py
"""
from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler

import notebook_common as C

MIRROR_MD5 = "ecd859abdf68c60cf1ab704966bdda6c"


def subject_level(frame, proba, classes):
    """Aggregate slice probabilities to the subject by the audit's rule: mean, then argmax."""
    out = frame[["subject", "label"]].copy()
    for i, c in enumerate(classes):
        out[f"p_{c}"] = proba[:, i]
    mean = out.groupby(["subject", "label"]).mean().reset_index()
    probs = mean[[f"p_{c}" for c in classes]].to_numpy()
    mean["pred"] = [classes[i] for i in probs.argmax(axis=1)]
    return mean


def run(frame, X, y, split_name, seed):
    if split_name == "grouped":
        train_ids, val_ids, test_ids = C.split_by_subject(frame["subject"].unique(), seed=seed)
        mask = lambda ids: frame["subject"].isin(ids).to_numpy()
        train_idx, test_idx = np.nonzero(mask(train_ids | val_ids))[0], np.nonzero(mask(test_ids))[0]
    else:
        train_idx, val_idx, test_idx = C.split_by_slice(frame, seed=seed)
        train_idx, test_idx = np.array(sorted(train_idx | val_idx)), np.array(sorted(test_idx))
    scaler = StandardScaler().fit(X[train_idx])
    model = SGDClassifier(loss="log_loss", alpha=1e-3, max_iter=30, tol=1e-3, random_state=seed)
    model.fit(scaler.transform(X[train_idx]), y[train_idx])
    proba = model.predict_proba(scaler.transform(X[test_idx]))
    part = frame.iloc[test_idx].reset_index(drop=True)
    subjects = subject_level(part, proba, list(model.classes_))
    return (C.accuracy(subjects["label"], subjects["pred"]),
            C.balanced_accuracy(subjects["label"], subjects["pred"]),
            len(subjects))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", default=None)
    ap.add_argument("--size", type=int, default=16)
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--out", default="restricted_cohort.json")
    args = ap.parse_args()

    frame = C.index_images(C.resolve_images_dir(args.images), every=4)
    X = C.pixel_features(frame, size=args.size)
    y = frame["label"].to_numpy()

    clinical_path = C.data_root("oasis_release", "oasis_cross-sectional.csv")
    if not os.path.isfile(clinical_path):
        print(f"input not found: {clinical_path}")
        print("The restriction needs the public-mirror clinical table for the CDR column.")
        return 2
    cl = pd.read_csv(clinical_path)
    cl["subject"] = cl["ID"].str.extract(r"^(OAS1_\d+)")
    documented = set(cl.loc[cl["CDR"].notna(), "subject"])
    print(f"subjects with a documented CDR: {len(documented)}")

    rows = []
    for cohort_name, mask in (("full", np.ones(len(frame), dtype=bool)),
                              ("restricted", frame["subject"].isin(documented).to_numpy())):
        part = frame[mask].reset_index(drop=True)
        Xc, yc = X[mask], y[mask]
        print(f"\ncohort {cohort_name}: {len(part)} slices, {part['subject'].nunique()} subjects")
        for split_name in ("image-random", "grouped"):
            acc, bal, n = run(part, Xc, yc, split_name, args.seed)
            rows.append({"cohort": cohort_name, "split": split_name, "accuracy": acc,
                         "balanced_accuracy": bal, "subjects": n})
            print(f"  {split_name:12s} accuracy {acc:.4f}  balanced {bal:.4f}  over {n} subjects")

    table = pd.DataFrame(rows)
    print()
    print("the split's cost, per cohort (image-random minus grouped)")
    for cohort in ("full", "restricted"):
        part = table[table.cohort == cohort].set_index("split")
        if set(part.index) != {"image-random", "grouped"}:
            continue
        print(f"  {cohort:12s} accuracy {part.loc['image-random', 'accuracy'] - part.loc['grouped', 'accuracy']:+.4f}, "
              f"balanced accuracy {part.loc['image-random', 'balanced_accuracy'] - part.loc['grouped', 'balanced_accuracy']:+.4f}")
    print()
    print("document against reconstruction")
    print("  document:        leakage stronger, performance argument gone")
    print("  reconstruction:  the direction above, from a re-implementation on 16x16 pixels")
    print("  verdict:         read the direction, not the levels; the features are not the arm's,")
    print("                   and the cohort rule is this script's reading of a sentence.")
    C.write_json(args.out, {"rows": rows})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

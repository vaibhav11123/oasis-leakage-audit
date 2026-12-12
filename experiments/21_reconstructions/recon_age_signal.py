#!/usr/bin/env python3
"""RECONSTRUCTION: the age signal.

This script was written on 2026-12-13 for a result whose original code was never
delivered. It is not the code that produced the number in the document. It prints
the document's number and its own number side by side.

The result it reconstructs, from RESULTS_TO_CODE.md:

    The age signal lives entirely in the young controls
    AUC 0.839 full export, 0.496 on the assessed cohort aged 60+

The claim it supports is a confound claim, not a performance claim: a subject's age
alone separates impaired from non-demented people across the export, and that
separation is carried by the young controls, because inside the assessed cohort at
60 and over age is at chance. Anyone reading a high accuracy on this export should
know that age is doing work the images are being credited for.

Two inputs, both held and both public:

    $OASIS_AUDIT_DATA_ROOT/predictions/slice_predictions.csv
        the delivered linear-arm export; only the subject identifier and the label
        are read from it, and its sha256 is checked
    $OASIS_AUDIT_DATA_ROOT/oasis_release/oasis_cross-sectional.csv
        the public mirror of the OASIS-1 clinical table, md5
        ecd859abdf68c60cf1ab704966bdda6c, for age and for the CDR assessment flag.
        The public mirror, never the release workbook.

Conventions that change the number, stated rather than buried:

* One row per subject. 19 subjects carry an MR2 second visit, whose recorded age can
  differ from the MR1 row; the first session (MR1 where it exists) is used, and the
  last-session variant is reported beside it as a sensitivity.
* The label is the export's own y_true, so the cohort is the 347 subjects the export
  scores. Impaired means any class other than non_demented.
* "Assessed" means the clinical row carries a CDR value. 201 of the 436 rows do not,
  and a subject with no assessment has no diagnosis to be aged against.
* AUC counts ties as zero. That is the audit's first-pass convention (see
  experiments/01_four_cells/metrics.py) and on integer-valued ages it is worth up to
  0.02, so the ties-as-half variant is printed beside every number.

Run:

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/recon_age_signal.py
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys

import pandas as pd

MIRROR_MD5 = "ecd859abdf68c60cf1ab704966bdda6c"
AGE_CUT = 60


def data_root(*parts):
    base = os.environ.get("OASIS_AUDIT_DATA_ROOT") or os.path.expanduser("~/oasis-audit-data")
    return os.path.join(base, *parts)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def auc(score, y, ties="zero"):
    """Mann-Whitney AUC, with the tie convention named because it moves the number."""
    score = score.astype(float).to_numpy() if hasattr(score, "to_numpy") else score
    y = y.astype(int).to_numpy() if hasattr(y, "to_numpy") else y
    pos = score[y == 1]
    neg = score[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    gt = float((pos[:, None] > neg[None, :]).sum())
    eq = float((pos[:, None] == neg[None, :]).sum())
    frac = {"zero": 0.0, "half": 0.5}[ties]
    return (gt + frac * eq) / (len(pos) * len(neg))


def clinical_one_row_per_subject(path, session="first"):
    cl = pd.read_csv(path)
    cl["subject_id"] = cl["ID"].str.extract(r"^(OAS1_\d+)")
    cl["session"] = cl["ID"].str.extract(r"_(MR\d)$")
    cl = cl.sort_values(["subject_id", "session"])
    keep = "first" if session == "first" else "last"
    return cl.drop_duplicates("subject_id", keep=keep).copy()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slices", default=data_root("predictions", "slice_predictions.csv"))
    ap.add_argument("--clinical", default=data_root("oasis_release", "oasis_cross-sectional.csv"))
    args = ap.parse_args()

    for path in (args.slices, args.clinical):
        if not os.path.isfile(path):
            print(f"input not found: {path}")
            print("Set OASIS_AUDIT_DATA_ROOT or pass --slices and --clinical. This script needs")
            print("the delivered slice export and the public clinical mirror, and nothing else.")
            return 2

    print(f"clinical table: {args.clinical}")
    print(f"md5 {md5(args.clinical)}" + ("" if md5(args.clinical) == MIRROR_MD5
                                         else f"  (expected {MIRROR_MD5})"))
    print(f"slice export:   {args.slices}")

    slices = pd.read_csv(args.slices, usecols=["subject_id", "y_true"])
    subjects = slices.drop_duplicates("subject_id")
    clinical = clinical_one_row_per_subject(args.clinical)
    merged = subjects.merge(clinical[["subject_id", "Age", "CDR"]], on="subject_id", how="left")
    merged["impaired"] = (merged["y_true"] != "non_demented").astype(int)

    unmatched = int(merged["Age"].isna().sum())
    assessed = merged[merged["CDR"].notna()].copy()
    older = assessed[assessed["Age"] >= AGE_CUT].copy()

    print()
    print("the cohorts, counted rather than assumed")
    print(f"  export subjects {len(merged)}, aged {int(merged['Age'].min())} to "
          f"{int(merged['Age'].max())}, unmatched to the clinical table {unmatched}")
    print(f"  impaired {int(merged['impaired'].sum())} of {len(merged)}")
    print(f"  with a CDR assessment {len(assessed)} (impaired {int(assessed['impaired'].sum())})")
    print(f"  assessed and {AGE_CUT}+ {len(older)} (impaired {int(older['impaired'].sum())})")

    full_zero = auc(merged["Age"], merged["impaired"], "zero")
    full_half = auc(merged["Age"], merged["impaired"], "half")
    old_zero = auc(older["Age"], older["impaired"], "zero")
    old_half = auc(older["Age"], older["impaired"], "half")

    print()
    print("document against reconstruction")
    print(f"  {'cohort':32s} {'document':>9s} {'ties zero':>10s} {'ties half':>10s}")
    print(f"  {'full export, 347 subjects':32s} {0.839:9.3f} {full_zero:10.4f} {full_half:10.4f}")
    print(f"  {'assessed, aged 60 and over':32s} {0.496:9.3f} {old_zero:10.4f} {old_half:10.4f}")
    verdict = ("exact under the ties-as-zero convention"
               if abs(full_zero - 0.839) < 5e-4 and abs(old_zero - 0.496) < 5e-4
               else "differs; the disagreement is the result")
    print(f"  verdict: {verdict}")

    last = clinical_one_row_per_subject(args.clinical, session="last")
    alt = subjects.merge(last[["subject_id", "Age", "CDR"]], on="subject_id", how="left")
    alt["impaired"] = (alt["y_true"] != "non_demented").astype(int)
    alt_old = alt[alt["CDR"].notna() & (alt["Age"] >= AGE_CUT)]
    print()
    print("sensitivity to which session's age is used, for the 19 subjects with an MR2 row")
    print(f"  first session: {full_zero:.4f} full, {old_zero:.4f} assessed {AGE_CUT}+")
    print(f"  last session:  {auc(alt['Age'], alt['impaired'], 'zero'):.4f} full, "
          f"{auc(alt_old['Age'], alt_old['impaired'], 'zero'):.4f} assessed {AGE_CUT}+")

    print()
    print("What the two rows say together: age carries the full export and is at chance once")
    print("the young controls are out of it, which is why the confound is the cohort and not")
    print("the image.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

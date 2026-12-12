#!/usr/bin/env python3
"""RECONSTRUCTION: the metadata channel, missingness as the label.

This script was written on 2026-12-13 for a result whose original code was never
delivered. It is not the code that produced the number in the document. It prints
the document's number and its own number side by side, and where they differ it
says so rather than adjusting anything to close the gap.

The result it reconstructs, from RESULTS_TO_CODE.md:

    The metadata channel: missingness is the label
    AUC 1.000 for a single MMSE-blank indicator on 436 rows

What the document says about it, in docs/withheld.md, and what this script repeats
because it is the whole point:

    A single "is MMSE blank" indicator scores AUC 1.000 on all 436 clinical rows.
    That is arithmetic, not measurement: blank CDR, MMSE and education are the same
    rows by data-entry construction. Kept out of the claim table because it is a
    warning about dataset construction, not a result.

So this is not a result being promoted into the paper. It is the arithmetic behind a
warning, written down so the warning can be checked.

Input: the public mirror of the OASIS-1 clinical table, 436 rows, md5
ecd859abdf68c60cf1ab704966bdda6c. It is the public mirror and not the release
workbook: the release workbook is under the OASIS-1 data use agreement and is not
shipped. Read from

    $OASIS_AUDIT_DATA_ROOT/oasis_release/oasis_cross-sectional.csv

or pass --clinical. The path is never absolute and nothing here hardcodes a root.

Run:

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/recon_metadata_channel.py
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys

import pandas as pd

# The public mirror this reconstruction was written against. The document does not
# carry a hash for it; this is the md5 of the file the row names.
MIRROR_MD5 = "ecd859abdf68c60cf1ab704966bdda6c"
BLANK = {"N/A", "NA", "n/a", "", "nan", "NaN", "None"}


def data_root(*parts):
    base = os.environ.get("OASIS_AUDIT_DATA_ROOT") or os.path.expanduser("~/oasis-audit-data")
    return os.path.join(base, *parts)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def is_blank(series):
    return series.astype(str).str.strip().isin(BLANK)


def auc_ties_zero(score, y):
    """Mann-Whitney AUC with ties counted as zero.

    The tie convention is stated because it changes the number: the audit's first
    pass counted ties as zero (see experiments/01_four_cells/metrics.py), and on
    integer-valued columns such as age that convention is worth up to 0.02.
    """
    pos = score[y == 1]
    neg = score[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    gt = (pos[:, None] > neg[None, :]).sum()
    return float(gt / (len(pos) * len(neg)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--clinical", default=data_root("oasis_release", "oasis_cross-sectional.csv"),
                    help="path to the public-mirror clinical table (default: under the data root)")
    ap.add_argument("--out", default=None, help="optional CSV path for the contingency table")
    args = ap.parse_args()

    if not os.path.isfile(args.clinical):
        print(f"input not found: {args.clinical}")
        print("Set OASIS_AUDIT_DATA_ROOT or pass --clinical. This script needs the public")
        print("mirror of the OASIS-1 clinical table and nothing else.")
        return 2

    digest = md5(args.clinical)
    print(f"clinical table: {args.clinical}")
    print(f"md5 {digest}" + ("" if digest == MIRROR_MD5 else f"  (expected {MIRROR_MD5})"))

    df = pd.read_csv(args.clinical)
    n_rows = len(df)
    df["subject_id"] = df["ID"].str.extract(r"^(OAS1_\d+)")
    n_subjects = df["subject_id"].nunique()
    mmse_blank = is_blank(df["MMSE"])
    cdr_blank = is_blank(df["CDR"])
    educ_blank = is_blank(df["Educ"])

    print()
    print("the table, counted rather than assumed")
    print(f"  rows {n_rows}, subjects {n_subjects}")
    print(f"  CDR assessed {int((~cdr_blank).sum())}, ever above zero "
          f"{int((pd.to_numeric(df['CDR'], errors='coerce') > 0).sum())}")
    print(f"  MMSE blank {int(mmse_blank.sum())}, CDR blank {int(cdr_blank.sum())}, "
          f"education blank {int(educ_blank.sum())}")
    print(f"  ages {int(df['Age'].min())} to {int(df['Age'].max())}")

    same = bool((mmse_blank == cdr_blank).all()) and bool((mmse_blank == educ_blank).all())
    print(f"  blank MMSE, CDR and education are the same rows: {same}")

    # The target this indicator separates perfectly is the row's own missingness.
    # There is no other target on these 436 rows for which it is defined: on the 235
    # assessed rows the indicator is constant zero, so it cannot separate them.
    y = cdr_blank.astype(int).to_numpy()
    score = mmse_blank.astype(int).to_numpy(dtype=float)
    own = auc_ties_zero(score, y)
    tp = int(((score == 1) & (y == 1)).sum())
    fp = int(((score == 1) & (y == 0)).sum())
    fn = int(((score == 0) & (y == 1)).sum())
    tn = int(((score == 0) & (y == 0)).sum())

    print()
    print("the channel")
    print("  target: the row carries no CDR, i.e. no diagnosis")
    print(f"  contingency, indicator x target: tp {tp}, fp {fp}, fn {fn}, tn {tn}")
    print(f"  AUC of the MMSE-blank indicator, ties as zero: {own:.4f}")

    on_assessed = score[~cdr_blank.to_numpy()]
    print(f"  on the {len(on_assessed)} assessed rows the indicator is constant "
          f"{int(on_assessed.min()) if len(on_assessed) else 'n/a'} to "
          f"{int(on_assessed.max()) if len(on_assessed) else 'n/a'}, so no AUC against impairment exists there")

    if args.out:
        pd.DataFrame({"mmse_blank": score, "cdr_blank": y}).to_csv(args.out, index=False)
        print(f"  contingency rows written to {args.out}")

    doc = 1.000
    print()
    print("document against reconstruction")
    print(f"  document:        {doc:.3f}")
    print(f"  reconstruction:  {own:.3f}")
    print(f"  agreement:       {'exact' if abs(own - doc) < 5e-4 else f'differs by {own - doc:+.4f}'}")
    print()
    print("Read the agreement as a check on arithmetic, not as a result. The indicator and")
    print("the target are the same data-entry act, so 1.000 is what this table must give.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Verify the two published AUCs in claim rows S01 and S02 against the per-subject file.

This is NOT the computation that produced them. It reads `rule_per_subject.csv`, which
`rule.py` writes (columns: subject, label, arm, wrong_acquisition, sim_wrong, sim_other,
mlp_score, flipped, rule, nn_score, nn_flipped), ranks the subject-arm rows by the signed
similarity difference and by its magnitude, and prints the AUC of the flip indicator
beside the published values: 0.815 and 0.792 for the signed difference (S01), 0.470 and
0.453 for the magnitude (S02).

Two things to read before comparing:

  * the published values are per fold, on a two-fold split that the delivered code does
    not define. This script pools all rows and reports one number per score and readout,
    so exact agreement is not expected and a difference is not evidence of an error.
  * the outcomes are the MLP flip (`flipped`) and the 1-NN flip (`nn_flipped`), because
    both are in the file. The published rows are the MLP's.

Interval: subject-level bootstrap, 2,000 draws, seed 11, the seed the run used for its
paired contrasts. Rows are resampled by subject, so both arms of a subject move together.

    python3 verify_S01_S02.py [--csv PATH] [--draws 2000] [--seed 11]
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "src")))
from oasis_audit.paths import root  # noqa: E402

PUBLISHED = {
    ("signed", "mlp"): "0.815 and 0.792, per fold (S01)",
    ("signed", "1nn"): "not published",
    ("magnitude", "mlp"): "0.470 and 0.453, per fold (S02)",
    ("magnitude", "1nn"): "not published",
}


def auc(y, s):
    """Rank AUC with ties counted half, the same convention as 04/boot.py."""
    y = np.asarray(y, bool)
    s = np.asarray(s, float)
    npos = int(y.sum())
    nneg = len(y) - npos
    if npos == 0 or nneg == 0:
        return float("nan")
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s), float)
    ranks[order] = np.arange(1, len(s) + 1)
    ss = s[order]
    i = 0
    while i < len(ss):
        j = i
        while j + 1 < len(ss) and ss[j + 1] == ss[i]:
            j += 1
        if j > i:
            ranks[order[i:j + 1]] = (i + 1 + j + 1) / 2.0
        i = j + 1
    return float((ranks[y].sum() - npos * (npos + 1) / 2.0) / (npos * nneg))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(root("wrong_label"), "out",
                                                 "rule_per_subject.csv"))
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    if not os.path.exists(a.csv):
        print("no per-subject file at %s" % a.csv)
        print("it is written by rule.py, which needs the 205-panel features; nothing to check")
        return 0
    d = pd.read_csv(a.csv)
    need = {"subject", "sim_wrong", "sim_other", "flipped", "nn_flipped"}
    missing = need - set(d.columns)
    if missing:
        print("file is missing columns: %s" % ", ".join(sorted(missing)))
        return 1
    d["signed"] = d.sim_wrong - d.sim_other
    d["magnitude"] = d.signed.abs()
    subs = list(dict.fromkeys(d.subject))
    idx = {s: np.array([i for i, x in enumerate(d.subject) if x == s]) for s in subs}
    rng = np.random.default_rng(a.seed)
    print("%d rows, %d subjects" % (len(d), len(subs)))
    print("%-10s %-4s %8s  %s" % ("score", "flip", "AUC", "95% interval and published value"))
    for score in ("signed", "magnitude"):
        for flip, name in (("flipped", "mlp"), ("nn_flipped", "1nn")):
            y = d[flip].values.astype(bool)
            s = d[score].values.astype(float)
            point = auc(y, s)
            bs = []
            for _ in range(a.draws):
                pick = rng.integers(0, len(subs), len(subs))
                rows = np.concatenate([idx[subs[k]] for k in pick])
                v = auc(y[rows], s[rows])
                if not np.isnan(v):
                    bs.append(v)
            lo, hi = (np.percentile(bs, 2.5), np.percentile(bs, 97.5)) if bs else (float("nan"),) * 2
            print("%-10s %-4s %8.3f  [%.3f, %.3f]  published: %s"
                  % (score, name, point, lo, hi, PUBLISHED[(score, name)]))
    print()
    print("pooled AUCs, not per fold: the published rows are per fold on a two-fold split")
    print("the delivered code does not define, so a difference here is not an error.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

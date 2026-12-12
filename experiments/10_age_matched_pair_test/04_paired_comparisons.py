#!/usr/bin/env python3
"""Paired comparisons on the matched pairs: does the image model add anything over atrophy?

Produces the result the paper states as "the model carries no disease information that
whole-brain volume does not already carry":

  * exact McNemar on the same 138 pairs, linear arm against nWBV, CNN arm against nWBV,
    and linear against CNN;
  * conditional accuracy, i.e. what each arm does on the pairs where the other channel
    ranks the wrong member, and on the pairs where it ranks the right one;
  * the same split by impaired rating (partner CDR 0.5 versus partner CDR >= 1.0);
  * the same-fold / cross-fold split, with nWBV as the fold-free control that shows whether
    a fold-restricted subset of pairs is simply harder.

Inputs
  $1  clinical table, oasis_cross-sectional.csv (OASIS-1, Washington University; the
      official CSV from the OASIS Brains site, mirrored at
      https://github.com/jddunn/dementia-progression-analysis/blob/master/oasis_cross-sectional.csv)
  $2  per-subject scores, oasis_subject_scores_kaggle.csv (columns subject_id, class, fold,
      p_impaired_linear, p_impaired_cnn; produced by the four-class pipeline arms)

Usage
  python3 04_paired_comparisons.py oasis_cross-sectional.csv oasis_subject_scores_kaggle.csv
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

import csv
import sys
from collections import defaultdict

from scipy.stats import binomtest

CLIN = sys.argv[1] if len(sys.argv) > 1 else (_root("oasis_release")+"/oasis_cs.txt")
SCORES = sys.argv[2] if len(sys.argv) > 2 else (_root("predictions")+"/oasis_subject_scores_kaggle-9d892b4f.csv")


def num(x):
    x = (x or "").strip()
    return None if x in ("", "N/A", "NA") else float(x)


def load_clinical(path):
    lines = open(path).read().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("ID,"))
    clin = {}
    for r in csv.DictReader(lines[start:]):
        sid = r["ID"].strip()
        subj, ses = sid.split("_MR")[0], sid.split("_MR")[1]
        rec = dict(subj=subj, ses=ses, age=num(r["Age"]), sex=r["M/F"].strip(),
                   cdr=num(r["CDR"]), nwbv=num(r["nWBV"]))
        if subj not in clin or (clin[subj]["ses"] != "MR1" and ses == "MR1"):
            clin[subj] = rec
    return clin


def load_scores(path):
    sc = {}
    for r in csv.DictReader(open(path)):
        sc[r["subject_id"].strip()] = dict(fold=int(r["fold"]), cls=r["class"],
                                           lin=float(r["p_impaired_linear"]),
                                           cnn=float(r["p_impaired_cnn"]))
    return sc


clin = load_clinical(CLIN)
sc = load_scores(SCORES)
lab = [v for v in clin.values() if v["cdr"] is not None]

# exact age, exact sex, documented CDR 0 against documented CDR >= 0.5, both in the export
strata = defaultdict(lambda: {"h": [], "i": []})
for v in lab:
    strata[(v["sex"], v["age"])]["h" if v["cdr"] == 0 else "i"].append(v)
P = [(h, i) for g in strata.values() for h in g["h"] for i in g["i"]
     if h["subj"] in sc and i["subj"] in sc]

LIN = lambda v: sc[v["subj"]]["lin"]
CNN = lambda v: sc[v["subj"]]["cnn"]
NBV = lambda v: -v["nwbv"]


def hit(fn, h, i):
    """1 if the impaired member scores higher, 0 if lower, None on a tie."""
    a, b = fn(h), fn(i)
    return 1 if b > a else 0 if b < a else None


print(f"pairs: {len(P)}")
print("\n=== exact McNemar, same pairs ===")
for name, (f1, f2) in {"linear vs nWBV": (LIN, NBV), "CNN vs nWBV": (CNN, NBV),
                       "linear vs CNN": (LIN, CNN)}.items():
    b = c = 0
    for h, i in P:
        x, y = hit(f1, h, i), hit(f2, h, i)
        if x == 1 and y == 0:
            b += 1
        if x == 0 and y == 1:
            c += 1
    print(f"  {name}: first only {b}, second only {c}, exact McNemar p={binomtest(b, b + c, 0.5).pvalue:.4f}")

print("\n=== conditional accuracy ===")
for name, f in (("linear", LIN), ("CNN", CNN)):
    for truth, label in ((0, "nWBV ranks WRONG"), (1, "nWBV ranks RIGHT")):
        sub = [(h, i) for h, i in P if hit(NBV, h, i) == truth]
        w = sum(hit(f, h, i) for h, i in sub)
        print(f"  on the {len(sub):3d} pairs where {label}, {name} arm gets {w} right = {w / len(sub):.3f}")
sub = [(h, i) for h, i in P if hit(LIN, h, i) == 0]
print(f"  on the {len(sub)} pairs where the linear arm fails, nWBV gets "
      f"{sum(hit(NBV, h, i) for h, i in sub)} right")

print("\n=== by impaired rating ===")
for name, f in (("linear", LIN), ("CNN", CNN), ("nWBV", NBV)):
    for lo, hi, label in ((0.5, 0.5, "partner CDR 0.5"), (1.0, 2.0, "partner CDR >= 1.0")):
        sub = [(h, i) for h, i in P if lo <= i["cdr"] <= hi]
        w = sum(hit(f, h, i) for h, i in sub)
        print(f"  {name:6s} {label}: {w}/{len(sub)} = {w / len(sub):.3f}")

print("\n=== same fold versus cross fold (nWBV is the fold-free control) ===")
same = [(h, i) for h, i in P if sc[h["subj"]]["fold"] == sc[i["subj"]]["fold"]]
cross = [(h, i) for h, i in P if sc[h["subj"]]["fold"] != sc[i["subj"]]["fold"]]
for name, f in (("linear", LIN), ("CNN", CNN), ("nWBV", NBV)):
    a = sum(hit(f, h, i) for h, i in same) / len(same)
    b = sum(hit(f, h, i) for h, i in cross) / len(cross)
    print(f"  {name:6s} same-fold {a:.3f} (n={len(same)}) vs cross-fold {b:.3f} (n={len(cross)})")

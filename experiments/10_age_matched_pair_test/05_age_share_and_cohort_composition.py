#!/usr/bin/env python3
"""How much of each score is age and sex, and who is actually in the export's classes.

Produces three results the paper states in words:

  1. Cohort composition: the 266 non-demented export subjects split into 119 with a
     documented CDR of 0 and 147 who were never assessed, plus the correction that CDR is
     recorded for 37 subjects aged 33-59, so "CDR was only run at 60 and over" is false
     against this table.
  2. The share of each score's discrimination that is age and sex: AUC before and after
     regressing age and sex out of the score (OLS on the logit scale for probabilities,
     raw scale for volume).
  3. The same AUCs restricted to the 166 labelled subjects aged 60 and over, where age
     carries almost nothing.

Inputs
  $1  clinical table, oasis_cross-sectional.csv (OASIS-1)
  $2  per-subject scores, oasis_subject_scores_kaggle.csv

Usage
  python3 05_age_share_and_cohort_composition.py oasis_cross-sectional.csv oasis_subject_scores_kaggle.csv
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

import csv
import statistics
import sys

import numpy as np

CLIN = sys.argv[1] if len(sys.argv) > 1 else (_root("oasis_release")+"/oasis_cs.txt")
SCORES = sys.argv[2] if len(sys.argv) > 2 else (_root("predictions")+"/oasis_subject_scores_kaggle-9d892b4f.csv")


def num(x):
    x = (x or "").strip()
    return None if x in ("", "N/A", "NA") else float(x)


lines = open(CLIN).read().splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("ID,"))
clin = {}
for r in csv.DictReader(lines[start:]):
    sid = r["ID"].strip()
    subj, ses = sid.split("_MR")[0], sid.split("_MR")[1]
    rec = dict(ses=ses, age=num(r["Age"]), sex=1.0 if r["M/F"].strip() == "M" else 0.0,
               cdr=num(r["CDR"]), nwbv=num(r["nWBV"]))
    if subj not in clin or (clin[subj]["ses"] != "MR1" and ses == "MR1"):
        clin[subj] = rec
sc = {r["subject_id"].strip(): (float(r["p_impaired_linear"]), float(r["p_impaired_cnn"]), r["class"])
      for r in csv.DictReader(open(SCORES))}

print("=== 1. who is in the export's classes ===")
nd = [k for k, v in sc.items() if v[2] == "non_demented"]
assessed = [k for k in nd if clin[k]["cdr"] is not None]
never = [k for k in nd if clin[k]["cdr"] is None]
print(f"non_demented in export: {len(nd)} = {len(assessed)} with CDR=0 "
      f"(mean age {statistics.mean([clin[k]['age'] for k in assessed]):.1f}) + "
      f"{len(never)} never assessed (mean age {statistics.mean([clin[k]['age'] for k in never]):.1f}, "
      f"range {min(clin[k]['age'] for k in never):.0f}-{max(clin[k]['age'] for k in never):.0f})")
c0 = [v for v in clin.values() if v["cdr"] == 0]
print(f"CDR=0 subjects: {len(c0)}, of whom under 60: {sum(1 for v in c0 if v['age'] < 60)}")
print("mean p_impaired_linear by export class:",
      {c: round(statistics.mean([v[0] for v in sc.values() if v[2] == c]), 3)
       for c in ("non_demented", "very_mild", "mild", "moderate")})
print("mean p_impaired_linear by documented CDR:",
      {c: round(statistics.mean([sc[k][0] for k in sc if clin[k]["cdr"] == c]), 3)
       for c in (0.0, 0.5, 1.0, 2.0)})

ids = [k for k in sc if clin[k]["cdr"] is not None]
age = np.array([clin[k]["age"] for k in ids])
sex = np.array([clin[k]["sex"] for k in ids])
y = (np.array([clin[k]["cdr"] for k in ids]) > 0).astype(int)
lin = np.array([sc[k][0] for k in ids])
cnn = np.array([sc[k][1] for k in ids])
nwbv = np.array([-clin[k]["nwbv"] for k in ids])


def auc(pos, neg):
    w = 0.0
    for a in pos:
        for b in neg:
            w += 1.0 if a > b else 0.5 if a == b else 0.0
    return w / (len(pos) * len(neg))


X = np.column_stack([np.ones(len(ids)), (age - age.mean()) / age.std(), sex])

print(f"\n=== 2. share of discrimination that is age and sex (n={len(ids)}, impaired {y.sum()}) ===")
print(f"raw AUC: age {auc(age[y == 1], age[y == 0]):.3f} | linear {auc(lin[y == 1], lin[y == 0]):.3f} "
      f"| cnn {auc(cnn[y == 1], cnn[y == 0]):.3f} | -nWBV {auc(nwbv[y == 1], nwbv[y == 0]):.3f}")
for name, v, logit_scale in (("linear", lin, True), ("cnn", cnn, True), ("-nWBV", nwbv, False)):
    z = np.log(np.clip(v, 1e-6, 1 - 1e-6) / (1 - np.clip(v, 1e-6, 1 - 1e-6))) if logit_scale else v
    beta, *_ = np.linalg.lstsq(X, z, rcond=None)
    r = z - X @ beta
    print(f"  {name}: raw {auc(v[y == 1], v[y == 0]):.3f} -> with age+sex regressed out "
          f"{auc(r[y == 1], r[y == 0]):.3f} (standardised age coefficient {beta[1]:.3f})")
print("correlation of score with age:",
      {n: round(float(np.corrcoef(v, age)[0, 1]), 3) for n, v in (("linear", lin), ("cnn", cnn), ("-nWBV", nwbv))})

print("\n=== 3. aged 60 and over only ===")
m = age >= 60
print(f"n={int(m.sum())}, impaired {int(y[m].sum())}: age {auc(age[m & (y == 1)], age[m & (y == 0)]):.3f}, "
      f"linear {auc(lin[m & (y == 1)], lin[m & (y == 0)]):.3f}, "
      f"cnn {auc(cnn[m & (y == 1)], cnn[m & (y == 0)]):.3f}, "
      f"-nWBV {auc(nwbv[m & (y == 1)], nwbv[m & (y == 0)]):.3f}")

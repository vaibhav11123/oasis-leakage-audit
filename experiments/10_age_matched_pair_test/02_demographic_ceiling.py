#!/usr/bin/env python3
"""The demographics-only ceiling: what accuracy age and sex alone reach on the CDR cohort.

Produces the paper's sentence that a classifier seeing nothing but age and sex already
reaches 4-class subject-level accuracy 0.600 on the 235 CDR-labelled subjects, inside the
interval of the image pipeline's patient-grouped number.

Method: class-conditional age density (Gaussian KDE, bandwidth from the MAD, one bandwidth
per class), times sex likelihood, times class prior; leave-one-out over the 235 subjects, so
the number is realisable rather than optimistic. Balanced accuracy and per-class recall are
reported beside accuracy because the 4-class task is imbalanced (priors 0.574 / 0.298 /
0.119 / 0.009). Bootstrap intervals resample subjects, 5000 reps, seed 20261212.

Inputs
  $1  clinical table, oasis_cross-sectional.csv (OASIS-1, Washington University; official CSV
      from the OASIS Brains site, mirrored at
      https://github.com/jddunn/dementia-progression-analysis/blob/master/oasis_cross-sectional.csv)

Usage
  python3 02_demographic_ceiling.py oasis_cross-sectional.csv
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

import csv
import random
import sys

import numpy as np

SRC = sys.argv[1] if len(sys.argv) > 1 else (_root("oasis_release")+"/oasis_cs.txt")
SEED = 20261212


def num(x):
    x = (x or "").strip()
    return None if x in ("", "N/A", "NA") else float(x)


lines = open(SRC).read().splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("ID,"))
seen = {}
for r in csv.DictReader(lines[start:]):
    sid = r["ID"].strip()
    subj, ses = sid.split("_MR")[0], sid.split("_MR")[1]
    if subj not in seen or (seen[subj]["ses"] != "MR1" and ses == "MR1"):
        seen[subj] = dict(subj=subj, ses=ses, age=num(r["Age"]),
                          sex=r["M/F"].strip(), cdr=num(r["CDR"]))
lab = sorted([v for v in seen.values() if v["cdr"] is not None], key=lambda v: v["subj"])
age = np.array([v["age"] for v in lab])
male = np.array([1.0 if v["sex"] == "M" else 0.0 for v in lab])
y4 = np.array([int(v["cdr"] * 2) for v in lab])          # 0, 1, 2, 4 -> class index
y2 = (y4 > 0).astype(int)


def kde_logpdf(x, sample, bw):
    if len(sample) == 0:
        return np.full_like(x, -1e9)
    d = (x[:, None] - sample[None, :]) / bw
    return np.log(np.exp(-0.5 * d ** 2).sum(1) / (len(sample) * bw * np.sqrt(2 * np.pi)) + 1e-300)


def predict(y, classes, loo=True):
    """Class probabilities from age KDE x sex x prior; leave-one-out when loo is True."""
    n = len(y)
    P = np.zeros((n, len(classes)))
    for i in range(n):
        tr = np.ones(n, bool)
        if loo:
            tr[i] = False
        logp = []
        for k in classes:
            sel = tr & (y == k)
            xs = age[sel]
            bw = max(1.4826 * np.median(np.abs(xs - np.median(xs))), 2.0) * len(xs) ** (-0.2)
            lp = kde_logpdf(age[i:i + 1], xs, bw)[0] + np.log(sel.sum() / tr.sum())
            p_m = (male[sel].sum() + 0.5) / (sel.sum() + 1.0)
            lp += np.log(p_m if male[i] == 1 else 1 - p_m)
            logp.append(lp)
        logp = np.array(logp)
        logp -= logp.max()
        P[i] = np.exp(logp) / np.exp(logp).sum()
    return np.array(classes)[P.argmax(1)]


def scores(y, classes, pred):
    acc = (pred == y).mean()
    rec = [(pred[y == k] == k).mean() for k in classes if (y == k).sum()]
    return acc, float(np.mean(rec)), rec


print(f"=== age+sex only, leave-one-out, {len(lab)} CDR-labelled subjects ===")
rng = random.Random(SEED)
idx = np.arange(len(lab))
for name, y, classes in (("4-class", y4, sorted(set(y4.tolist()))), ("binary", y2, [0, 1])):
    pred = predict(y, classes)
    acc, ba, rec = scores(y, classes, pred)
    A, B = [], []
    for _ in range(5000):
        b = np.array(rng.choices(idx, k=len(idx)))
        yb, pb = y[b], pred[b]
        A.append((pb == yb).mean())
        rb = [(pb[yb == k] == k).mean() for k in classes if (yb == k).sum()]
        B.append(np.mean(rb))
    A.sort(); B.sort()
    print(f"  {name}: acc={acc:.3f} [95% {A[125]:.3f},{A[4874]:.3f}] BA={ba:.3f} "
          f"[95% {B[125]:.3f},{B[4874]:.3f}] per-class recall={[round(r, 2) for r in rec]} "
          f"priors={[round(float((y == k).mean()), 3) for k in classes]}")
print(f"  majority-class baseline: 4-class {(y4 == 0).mean():.3f}, binary {(y2 == 0).mean():.3f}")

print("\n=== same model fitted and evaluated on all subjects (optimistic ceiling) ===")
for name, y, classes in (("4-class", y4, sorted(set(y4.tolist()))), ("binary", y2, [0, 1])):
    acc, ba, _ = scores(y, classes, predict(y, classes, loo=False))
    print(f"  {name}: acc={acc:.3f} BA={ba:.3f}")

print("\n=== crudest demographic rule: age >= threshold implies impaired (binary) ===")
best = None
for t in range(55, 90):
    pred = (age >= t).astype(int)
    acc = (pred == y2).mean()
    ba = 0.5 * ((pred[y2 == 0] == 0).mean() + (pred[y2 == 1] == 1).mean())
    if best is None or acc > best[1]:
        best = (t, acc, ba)
print(f"  best single age threshold: age >= {best[0]} -> acc={best[1]:.3f}, balanced acc={best[2]:.3f}")

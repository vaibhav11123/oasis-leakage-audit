#!/usr/bin/env python3
"""Recompute what can be recomputed from this probe's outputs and fail on drift.

The scores themselves need the archive and the decode; this checks the structure they rest on:
the panel's assignments, the fold partition, the gallery arithmetic, the asserts the run recorded,
and every arithmetic relation inside the curve the paper would quote.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")
CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
CLASSES = ["Non Demented", "Very mild Dementia", "Mild Dementia", "Moderate Dementia"]

problems = []
checked = 0


def check(cond, msg):
    global checked
    checked += 1
    if not cond:
        problems.append(msg)


inv = json.load(open(os.path.join(OUT, "inventory.json"), encoding="utf-8"))
panel = json.load(open(os.path.join(OUT, "panel.json"), encoding="utf-8"))
cells = json.load(open(os.path.join(OUT, "curve_cells.json"), encoding="utf-8"))
pooled = json.load(open(os.path.join(OUT, "curve_pooled.json"), encoding="utf-8"))
rows = list(csv.DictReader(open(os.path.join(OUT, "curve.csv"), encoding="utf-8")))

# inventory against the config and the panel
check(inv["zip_sha256"] == CFG["inputs"]["hashes"]["zip_sha256"], "inventory zip hash differs from config")
check(inv["eligible_patients"] == panel["n_patients"], "eligible patients differ from the panel size")
check(inv["positions"] == [100, 160], "position range is not 100 to 160")
check(all(n == 61 for n in inv["slice_counts"].values()) or inv["slice_counts"] == {"61": 1417},
      "some acquisition is not 61 slices")

# panel assignments
pats = panel["patients"]
check(len(pats) == 347, "panel is not 347 patients")
check(len({p["patient"] for p in pats}) == len(pats), "a patient appears twice in the panel")
check(all(p["eval_acq"] != p["exposure_acq"] for p in pats), "an exposure acquisition is the evaluation one")
check(all(p["eval_acq"] < p["exposure_acq"] for p in pats), "the exposure acquisition is not the next one")
check(panel["positions"] == CFG["params"]["evaluation_positions"], "positions differ from the config")
check(panel["evaluation_slices"] == len(pats) * len(CFG["params"]["evaluation_positions"]), "evaluation slice count")

# folds: disjoint, five, and the class supports add up
by_fold = {}
for p in pats:
    by_fold.setdefault(p["fold"], []).append(p)
check(sorted(by_fold) == list(range(CFG["params"]["folds"]["n"])), "folds are not 0 to 4")
check(sum(len(v) for v in by_fold.values()) == len(pats), "folds do not partition the panel")
check(all(p["fold"] == f for f, v in by_fold.items() for p in v), "a patient's fold disagrees with its fold list")
support = Counter(p["class"] for p in pats)
check(support["Non Demented"] == 266 and support["Very mild Dementia"] == 58
      and support["Mild Dementia"] == 21 and support["Moderate Dementia"] == 2,
      "panel class supports are not 266 / 58 / 21 / 2")
for f, v in by_fold.items():
    got = Counter(p["class"] for p in v)
    want = panel["fold_class_supports"][str(f)]
    check(all(got[c] == want[c] for c in CLASSES), "fold %d class supports drift from the panel" % f)

# the asserts the run recorded
for k, v in cells["asserts"].items():
    if k == "unmatched_replacements":
        check(int(v) == 0, "a replacement was unmatched")
    else:
        check(bool(v), "assert %s is false" % k)

# gallery arithmetic: constant within a fold, and consistent with the patient counts
for f, size in cells["gallery_sizes"].items():
    n_train = len(pats) - len(by_fold[int(f)])
    check(size == n_train * 61, "fold %s gallery is not 61 rows per training patient" % f)
check(len({c["gallery_rows"] for c in cells["cells"] if c["fold"] == 0}) == 1, "gallery size moves with the dose")

# cells: every fold and dose present exactly once
seen = Counter((c["fold"], c["dose"]) for c in cells["cells"])
check(set(seen.values()) == {1}, "a fold-dose cell is missing or duplicated")
check(len(cells["cells"]) == CFG["params"]["folds"]["n"] * len(CFG["params"]["doses"]), "cell count is not folds times doses")

# pooled against the cells, and the arithmetic inside the curve
for row in rows:
    dose = int(row["dose"])
    acc = sum(c["accuracy"] * c["n_patients"] for c in cells["cells"] if c["dose"] == dose) / \
        sum(c["n_patients"] for c in cells["cells"] if c["dose"] == dose)
    check(abs(acc - float(row["accuracy"])) < 1e-6, "dose %d pooled accuracy is not the fold-weighted mean" % dose)
    rec = [float(row["recall_" + n]) for n in ("non_demented", "very_mild", "mild", "moderate")]
    check(abs(sum(rec) / 4 - float(row["balanced_accuracy"])) < 1e-6,
          "dose %d balanced accuracy is not the mean of the four recalls" % dose)
base = rows[0]
for row in rows:
    check(abs((float(row["accuracy"]) - float(base["accuracy"])) - float(row["delta_accuracy"])) < 1e-6,
          "dose %s accuracy delta is not the change from dose zero" % row["dose"])
    check(abs((float(row["balanced_accuracy"]) - float(base["balanced_accuracy"]))
              - float(row["delta_balanced"])) < 1e-6,
          "dose %s balanced delta is not the change from dose zero" % row["dose"])
    check(float(row["delta_accuracy_lo"]) <= float(row["delta_accuracy_hi"]),
          "dose %s accuracy interval is inverted" % row["dose"])
    check(float(row["delta_balanced_lo"]) <= float(row["delta_balanced_hi"]),
          "dose %s balanced interval is inverted" % row["dose"])

check([int(r["dose"]) for r in rows] == CFG["params"]["doses"], "curve.csv doses differ from the config")
check(pooled["n_patients"] == len(pats), "pooled patient count differs from the panel")
check(abs(pooled["doses"][0]["accuracy"] - float(rows[0]["accuracy"])) < 1e-6,
      "curve_pooled and curve.csv disagree at dose zero")

print("verify exposure_curve_20261215: %d values checked, %d problem(s)" % (checked, len(problems)))
for p in problems:
    print("  PROBLEM " + p)
sys.exit(1 if problems else 0)

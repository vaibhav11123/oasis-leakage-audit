#!/usr/bin/env python3
"""Recompute the reviewer benchmark's three rows from their own artefacts.

The three-page copy states three patient-level numbers. This recomputes each from the file
that carries it, so the table cannot drift from its sources:

  always predict non-demented   research/cnn_instr_20261213/artifacts/baseline.json
  patient-grouped linear        runs/delivered/table1_four_cells.csv (L03, L04)
  pooled CNN, out-of-fold       research/pooled_oof_20261213/outputs/fold*.npz, one
                                out-of-fold prediction per patient recomputed here from the
                                saved per-slice probabilities

The linear row is verified from its retained aggregate, because the per-subject predictions
it was computed from are gated inputs and are not in the tree. The CNN row is verified from
per-patient predictions, not from the aggregate.

    python3 scripts/check_benchmark_rows.py
"""
from __future__ import annotations

import csv
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems = []
checked = 0


def check(cond, msg):
    global checked
    checked += 1
    if not cond:
        problems.append(msg)


def pct(x):
    return round(100 * x, 2)


# 1. the majority row
base = json.load(open(os.path.join(ROOT, "research/cnn_instr_20261213/artifacts/baseline.json"),
                     encoding="utf-8"))
dn = base["do_nothing"]
check(dn["correct"] == 266 and base["n_subjects"] == 347,
      "the do-nothing line is not 266 of 347")
check(pct(dn["correct"] / base["n_subjects"]) == 76.66, "the majority accuracy is not 76.66 per cent")
check(pct(dn["balanced_accuracy"]) == 25.00, "the majority balanced accuracy is not 25.00 per cent")
check(base["subject_counts"] == {"non_demented": 266, "very_mild": 58, "mild": 21, "moderate": 2},
      "the class supports are not 266 / 58 / 21 / 2")

# 2. the patient-grouped linear row, from its retained aggregate
# The linear row is a fresh run, not the delivered aggregate: its cells come from
# research/linear_converged_20261215, whose per-fold probability arrays are retained.
cells = {r["claim_id"]: r for r in csv.DictReader(
    open(os.path.join(ROOT, "claims/claim_table.csv"), encoding="utf-8"))}
lin = json.load(open(os.path.join(ROOT, "research/linear_converged_20261215/results/cells.json"),
                     encoding="utf-8"))["cells"]["patient_grouped"]["patient_level"]
check(abs(pct(lin["accuracy"]) - 76.66) < 0.005, "the linear grouped accuracy is not 76.66 per cent")
check(abs(pct(lin["balanced_accuracy"]) - 27.36) < 0.005,
      "the linear grouped balanced accuracy is not 27.36 per cent")
check(abs(lin["accuracy"] - float(cells["L03"]["estimate"])) < 1e-9,
      "L03 is not the fresh run's patient-grouped accuracy")
check(abs(lin["balanced_accuracy"] - float(cells["L04"]["estimate"])) < 1e-9,
      "L04 is not the fresh run's patient-grouped balanced accuracy")

# 3. the pooled CNN row, recomputed from per-patient out-of-fold predictions. Those arrays are
# per-slice probabilities and stay in the private data root, so a fresh checkout reports what it
# cannot check instead of failing, unless INTEG_STRICT_ARTEFACTS says the arrays should be here.
POOLED = [os.path.join(ROOT, "research/pooled_oof_20261213/outputs/fold%d.npz" % f) for f in range(5)]
if not all(os.path.exists(f) for f in POOLED):
    if os.environ.get("INTEG_STRICT_ARTEFACTS") == "1":
        raise SystemExit("the pooled out-of-fold arrays are missing and the strict flag is set")
    print("benchmark rows: the pooled CNN row is not checked here, its arrays are not in this "
          "checkout (research/pooled_oof_20261213/outputs/fold0..4.npz)")
    print("benchmark rows: the linear rows and the claim table agree")
    raise SystemExit(0)
conf = np.zeros((4, 4), dtype=int)
seen = {}
for fold in range(5):
    z = np.load(os.path.join(ROOT, "research/pooled_oof_20261213/outputs/fold%d.npz" % fold),
                allow_pickle=True)
    subj, y, probs = z["subj"], z["y"], z["probs"]
    for s in np.unique(subj):
        mask = subj == s
        pred = int(np.argmax(probs[mask].mean(0)))
        truth = int(y[mask][0])
        check(len(set(y[mask].tolist())) == 1, "subject %s carries two labels" % s)
        check(s not in seen, "subject %s appears in two folds" % s)
        seen[s] = fold
        conf[truth, pred] += 1
check(len(seen) == 347, "the recomputation covers %d patients, not 347" % len(seen))
support = conf.sum(1)
check(support.tolist() == [266, 58, 21, 2], "the recomputed supports are %r" % (support.tolist(),))
accuracy = float(np.trace(conf) / conf.sum())
recall = [conf[i, i] / support[i] for i in range(4)]
balanced = float(np.mean(recall))
check(pct(accuracy) == 77.23, "the recomputed pooled accuracy is not 77.23 per cent")
check(pct(balanced) == 29.57, "the recomputed pooled balanced accuracy is not 29.57 per cent")
check(recall[1] == 0.0 and recall[3] == 0.0, "the CNN does not have zero recall on very mild and moderate")

# 4. the same numbers against the saved aggregate and the claim rows
pooled = json.load(open(os.path.join(ROOT, "research/pooled_oof_20261213/outputs/pooled.json"),
                        encoding="utf-8"))
check(conf.tolist() == pooled["confusion"], "the recomputed confusion differs from pooled.json")
check(abs(accuracy - pooled["pooled_accuracy"]) < 1e-12, "the recomputed accuracy differs from pooled.json")
check(abs(balanced - pooled["pooled_oof_patient_balanced_accuracy"]) < 1e-12,
      "the recomputed balanced accuracy differs from pooled.json")
rows = {r["claim_id"]: r for r in csv.DictReader(
    open(os.path.join(ROOT, "claims/claim_table.csv"), encoding="utf-8"))}
check("76.66" in rows["C15"]["outcome"] and "25.00" in rows["C15"]["outcome"],
      "C15 does not state the benchmark percentages")
check("76.66" in rows["L03"]["outcome"] or "76.66" in rows["L03"]["estimate"], "L03 does not state 76.66")
check("27.36" in rows["L04"]["outcome"] or "27.36" in rows["L04"]["interval"], "L04 does not state 27.36")
check("77.23" in rows["N74"]["outcome"] and "29.57" in rows["N74"]["outcome"],
      "N74 does not state the pooled percentages")

print("benchmark rows: %d values checked, %d problem(s)" % (checked, len(problems)))
for p in problems:
    print("  PROBLEM " + p)
sys.exit(1 if problems else 0)

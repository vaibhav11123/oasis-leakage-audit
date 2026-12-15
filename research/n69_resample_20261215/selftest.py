#!/usr/bin/env python3
"""The regression fixture for the withdrawn N69 statistic. No data needed.

Eight majority patients and two minority patients, every one of them predicted majority.

  accuracy                        0.80
  balanced accuracy (macro)       0.50
  the withdrawn statistic         0.80, which is the accuracy again

That gap is the bug. The fixture fails if balanced accuracy is ever computed by averaging one
within-class indicator per patient over all patients, and it fails if the paired resample stops
being paired: the second test changes one minority patient's prediction and asserts that
majority recall holds still while minority recall moves.

    python3 research/n69_resample_20261215/selftest.py
"""
from __future__ import annotations

import sys

import numpy as np

from paired import (accuracy, align_arms, macro_recall, paired_macro_recall, recall_by_class,
                    withdrawn_balanced_accuracy)

problems = []
checked = 0


def check(cond, msg):
    global checked
    checked += 1
    if not cond:
        problems.append(msg)


def fixture():
    """Eight majority patients, two minority, all predicted majority."""
    y = np.array([0] * 8 + [1] * 2, dtype=int)
    pred = np.zeros(10, dtype=int)
    return pred, y


def main():
    pred, y = fixture()

    # 1. the metric the fixture pins
    check(abs(accuracy(pred, y) - 0.80) < 1e-12, "fixture accuracy is not 0.80")
    check(abs(macro_recall(pred, y) - 0.50) < 1e-12, "fixture balanced accuracy is not 0.50")
    rec = recall_by_class(pred, y)
    check(rec[0] == 1.0 and rec[1] == 0.0, "fixture class recalls are not 1.0 and 0.0")

    # 2. the original bug, reproduced: the withdrawn statistic returns the accuracy
    check(abs(withdrawn_balanced_accuracy(pred, y) - 0.80) < 1e-12,
          "the withdrawn statistic no longer reproduces the bug it was withdrawn for")
    check(abs(withdrawn_balanced_accuracy(pred, y) - macro_recall(pred, y)) > 0.29,
          "the fixture does not separate the withdrawn statistic from macro recall")

    # 3. a paired edit that moves minority recall and leaves majority recall fixed
    edited = pred.copy()
    edited[8] = 1
    check(abs(accuracy(edited, y) - 0.90) < 1e-12, "edited accuracy is not 0.90")
    check(abs(macro_recall(edited, y) - 0.75) < 1e-12, "edited balanced accuracy is not 0.75")
    check(recall_by_class(edited, y)[0] == recall_by_class(pred, y)[0],
          "the edit moved majority recall")
    check(recall_by_class(edited, y)[1] != recall_by_class(pred, y)[1],
          "the edit did not move minority recall")
    check(abs((accuracy(edited, y) - accuracy(pred, y)) - 0.10) < 1e-12, "accuracy change is not 0.10")
    check(abs((macro_recall(edited, y) - macro_recall(pred, y)) - 0.25) < 1e-12,
          "balanced-accuracy change is not 0.25")

    # 4. the paired resample reports the difference of two macro recalls, and is deterministic
    boot = paired_macro_recall(edited, pred, y, 500, 20261215)
    check(abs(boot["mean"] - 0.25) < 1e-12, "the resample's point estimate is not the direct difference")
    check(boot["ci"][0] <= boot["mean"] <= boot["ci"][1], "the interval does not contain its own estimate")
    again = paired_macro_recall(edited, pred, y, 500, 20261215)
    check(boot["ci"] == again["ci"], "the same seed did not reproduce the interval")
    # two minority patients means a draw can pick the same one twice, so the interval is wider
    # than the estimate, but the edit only ever adds a correct minority patient: never below.
    check(boot["ci"][0] >= 0.0, "the fixture interval runs below zero on an edit that only helps")
    check(boot["ci"][1] > boot["mean"], "the fixture interval is degenerate at two patients a class")

    # 5. misaligned patient ids are rejected rather than silently aligned
    ids = ["p%d" % i for i in range(10)]
    shuffled = ids[:]
    shuffled[0], shuffled[1] = shuffled[1], shuffled[0]
    try:
        align_arms(ids, shuffled)
        check(False, "align_arms accepted two arms in different orders")
    except ValueError:
        check(True, "")
    try:
        align_arms(ids, ids[:-1])
        check(False, "align_arms accepted two arms of different lengths")
    except ValueError:
        check(True, "")
    try:
        align_arms(ids + [ids[0]], ids + [ids[0]])
        check(False, "align_arms accepted a duplicated patient id")
    except ValueError:
        check(True, "")
    check(align_arms(ids, ids[:])[0] == ids, "align_arms rejected two aligned arms")

    print("selftest n69_resample_20261215: %d checks, %d problem(s)" % (checked, len(problems)))
    for p in problems:
        print("  PROBLEM " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

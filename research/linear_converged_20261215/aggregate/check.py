#!/usr/bin/env python3
"""Verify the headline metrics of the four evaluation cells from aggregate counts alone.

    python3 check.py            # in this directory, or pass --file path/to/aggregate.json

For each of the four cells (two split policies by two scoring units) it recomputes accuracy and
balanced accuracy from the confusion matrix, and for each scoring unit it computes the exact McNemar
test from the paired correctness counts. It needs nothing but Python's standard library: no data, no
predictions, no subject identifiers, no access to the study's repository.

Balanced accuracy is the mean of the per-class recalls, over the classes present in the matrix.
The McNemar p-value is exact and two-sided: twice the smaller tail of a binomial with n = b + c and
p = 0.5, capped at 1.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def accuracy(m):
    total = sum(sum(r) for r in m)
    return sum(m[i][i] for i in range(len(m))) / total if total else float("nan")


def balanced_accuracy(m):
    recalls = []
    for i, row in enumerate(m):
        support = sum(row)
        if support:
            recalls.append(m[i][i] / support)
    return sum(recalls) / len(recalls) if recalls else float("nan")


def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=os.path.join(HERE, "aggregate.json"))
    a = ap.parse_args()
    data = json.load(open(a.file, encoding="utf-8"))
    expected = data.get("expected", {})
    problems = 0

    print("%-28s %10s %10s %8s" % ("cell", "accuracy", "balanced", "n"))
    for name in sorted(data["matrices"]):
        m = data["matrices"][name]
        acc, bal = accuracy(m), balanced_accuracy(m)
        n = sum(sum(r) for r in m)
        print("%-28s %10.4f %10.4f %8d" % (name, acc, bal, n))
        want = expected.get(name)
        if want:
            if abs(round(acc, 4) - round(want["accuracy"], 4)) > 1e-9:
                print("  MISMATCH accuracy: computed %.4f, the report says %.4f" % (acc, want["accuracy"]))
                problems += 1
            if abs(round(bal, 4) - round(want["balanced_accuracy"], 4)) > 1e-9:
                print("  MISMATCH balanced accuracy: computed %.4f, the report says %.4f"
                      % (bal, want["balanced_accuracy"]))
                problems += 1

    print("\n%-16s %6s %6s %6s %6s %12s" % ("paired unit", "both", "a-only", "b-only", "neither", "McNemar p"))
    for unit in sorted(data["paired"]):
        p = data["paired"][unit]
        b, c = p["only_slice_random"], p["only_patient_grouped"]
        pv = exact_mcnemar(b, c)
        print("%-16s %6d %6d %6d %6d %12.3g"
              % (unit, p["both_correct"], b, c, p["neither_correct"], pv))
        want = expected.get("paired." + unit)
        if want and abs(pv - want["mcnemar_p"]) > max(1e-12, 1e-6 * want["mcnemar_p"]):
            print("  MISMATCH McNemar: computed %.6g, the report says %.6g" % (pv, want["mcnemar_p"]))
            problems += 1

    print("\naggregate check: %d cell(s), %d problem(s)" % (len(data["matrices"]), problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

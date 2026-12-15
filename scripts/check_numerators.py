#!/usr/bin/env python3
"""A numerator has to be the kind of count its metric can carry.

The fault this replaces: every derived numerator was the stored estimate multiplied by the cohort
size, whatever the metric was. So CNN balanced accuracy was carried as `178 of 347`, grouped linear
balanced accuracy as `95 of 347`, and a 19.59-point inflation as `6798 of 347`. None of those is a
count of anything. A balanced accuracy is a mean over classes; a difference in points is a
subtraction of two proportions.

The rules, keyed by metric:

  - a proportion of counted units (accuracy, recall, specificity) may carry `A of B`, and A/B must
    agree with the estimate to within one unit of B;
  - a macro average over classes may not carry a single count: it carries the per-class vector, or
    says why it cannot;
  - a difference in points may not carry one at all;
  - anything else, from an AUROC to a correlation, may not either.

Four fixtures run first and must fail or pass as stated, so the rules are tested rather than
asserted. Then the real table is checked.

    python3 scripts/check_numerators.py     # exit 1 on any row that breaks its metric's rule
"""
from __future__ import annotations

import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from fill_numerators import metric_kind  # noqa: E402

COUNT = re.compile(r"(\d[\d,]*)\s+of\s+(\d[\d,]*)")


def complaint(metric, numerator, estimate):
    """Why this numerator is wrong for this metric, or None when it is acceptable."""
    kind = metric_kind(metric)
    text = (numerator or "").strip()
    if not text:
        return "no numerator and no reason"
    explained = text.startswith(("none:", "not applicable:"))
    if kind == "macro":
        if COUNT.search(text) and not text.startswith("per class"):
            return ("a macro average cannot carry one count; it needs the per-class vector or a "
                    "reason it has none")
        if not (text.startswith("per class") or explained):
            return "a macro average must carry the per-class vector or say why it cannot"
        return None
    if kind == "points":
        if COUNT.search(text) and not explained:
            return "a difference in points cannot carry a count"
        return None if explained else "a difference in points must say it has no count"
    if kind == "composite":
        if explained or re.match(r"^[a-z_ ,-]+:\s*\d", text):
            return None
        return "a row reporting several metrics must name the sub-metric a count belongs to"
    if kind == "other":
        if COUNT.search(text) and not explained:
            return "this metric is not a proportion of counted units"
        return None
    if kind == "proportion":
        if explained:
            return None
        m = COUNT.search(text)
        if not m:
            return "a proportion must carry a count or say why it cannot"
        a, b = int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))
        if b == 0:
            return "a count over zero units"
        est = re.search(r"-?\d+\.\d+", estimate or "")
        if est and abs(a / b - float(est.group(0))) > max(0.0015, 1.0 / b):
            return "the count does not agree with the estimate to within one unit"
        return None
    return None


FIXTURES = [
    ("a sourced ordinary accuracy is accepted",
     "accuracy", "288 of 347 (confusion diagonal 288, total 347)", "0.8300", None),
    ("178 of 347 is rejected for a balanced accuracy",
     "balanced_accuracy", "178 of 347 (derived: stored estimate x stored n)", "0.5140",
     "a macro average cannot carry one count"),
    ("an invented numerator is rejected for a points gap",
     "inflation", "6798 of 347 (derived: stored estimate x stored n)", "19.59 points",
     "a difference in points cannot carry a count"),
    ("a tracked aggregate with no replay inputs is allowed to say it has no count",
     "accuracy", "none: the artefact stores a rounded proportion, not a count", "0.8300", None),
]


def main() -> int:
    problems = 0
    for label, metric, numerator, estimate, want in FIXTURES:
        why = complaint(metric, numerator, estimate)
        ok = (why is None) if want is None else (why is not None and want in why)
        print(("  ok   " if ok else "  FAIL ") + label)
        if not ok:
            problems += 1
            print("         got: %s" % why)

    checked, bad = 0, []
    with open(os.path.join(ROOT, "claims", "claim_table.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            checked += 1
            why = complaint(row.get("metric"), row.get("numerator"), row.get("estimate"))
            if why:
                bad.append("%s (%s): %s" % (row["claim_id"], row.get("metric"), why))
    for line in bad:
        print("  FAIL " + line)
    print("numerators: %d fixtures, %d row(s) checked, %d problem(s)"
          % (len(FIXTURES), checked, problems + len(bad)))
    return 1 if problems or bad else 0


if __name__ == "__main__":
    sys.exit(main())

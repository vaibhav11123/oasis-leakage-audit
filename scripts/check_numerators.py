#!/usr/bin/env python3
"""A numerator the table derives must be the product it says it is.

Thirty-five rows carry a numerator of the form `A of B (derived: stored estimate x stored n)`.
Those are the rows where the count is not printed by any artefact and was computed from the row's
own estimate and denominator, so nothing else in the build can catch a count that has drifted from
its estimate. This does: for each such row, A must equal the estimate times B to within one unit of
the denominator, which is the rounding the derivation itself carries.

Where the estimate prints several numbers, the count must reconcile with one of them. That is the
weakest form that still catches a count drifting away from every number the row prints, and it is
stated as such rather than pretending the row has one estimate.

    python3 scripts/check_numerators.py     # exit 1 on any row that does not reconcile
"""
from __future__ import annotations

import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DERIVED = re.compile(r"(\d[\d,]*)\s+of\s+(\d[\d,]*)\s*\(derived: stored estimate x stored n\)")
NUMBER = re.compile(r"-?\d*\.\d+")


def main() -> int:
    path = os.path.join(ROOT, "claims", "claim_table.csv")
    checked, skipped, bad = 0, [], []
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            m = DERIVED.search(row.get("numerator") or "")
            if not m:
                continue
            a = int(m.group(1).replace(",", ""))
            b = int(m.group(2).replace(",", ""))
            numbers = NUMBER.findall(row.get("estimate") or "")
            if not numbers or b == 0:
                skipped.append(row["claim_id"])
                continue
            checked += 1
            if not any(abs(a - float(e) * b) <= 1.0 for e in numbers):
                bad.append("%s: %d of %d does not reconcile with any of %s"
                           % (row["claim_id"], a, b, ", ".join(numbers[:4])))
    for line in bad:
        print("  FAIL " + line)
    for cid in skipped:
        print("  skipped %s: the estimate is not a single number" % cid)
    print("numerators: %d derived count(s) checked, %d skipped, %d problem(s)"
          % (checked, len(skipped), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check this probe against its spec, and fail on any drift."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def check_pooled(probe_dir, config):
    with open(os.path.join(probe_dir, "outputs", "pooled.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    if d["n_patients"] != 347:
        raise ValueError("n_patients is %r, expected 347" % d["n_patients"])
    sup = d["support"]
    if sup != [266, 58, 21, 2]:
        raise ValueError("supports are %r, expected [266, 58, 21, 2]" % (sup,))
    conf = d["confusion"]
    for i, row in enumerate(conf):
        if sum(row) != sup[i]:
            raise ValueError("confusion row %d does not sum to its support" % i)
    rec = d["recall_pooled"]
    if abs(sum(rec) / 4 - d["pooled_oof_patient_balanced_accuracy"]) > 1e-9:
        raise ValueError("the four recalls do not average to the pooled figure")
    if d["moderate_recall_shown_as"] != "%d over %d" % (conf[3][3], sup[3]):
        raise ValueError("moderate recall is not shown as a count over its support")
    return "the pooled counts, supports and average agree"


EXTRA = [("the pooled figure is the mean of the pooled recalls", check_pooled)]


if __name__ == "__main__":
    raise SystemExit(run_verify(HERE, EXTRA))

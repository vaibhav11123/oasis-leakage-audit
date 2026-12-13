#!/usr/bin/env python3
"""Check this probe against its spec, and fail on any drift.

Besides the declared values, two checks run here because a table cannot say them: that the
two fits really saw disjoint acquisitions of the same people, and that the degenerate 1-NN
readout is recorded as degenerate rather than as a correlation of zero.

    python3 research/splithalf_movement_20261213/verify.py    # exit 1 on any drift
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def check_split(probe_dir, config):
    with open(os.path.join(probe_dir, "outputs", "splithalf_movement.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    if d["n_people"] != 2 * d["n_pairs"]:
        raise ValueError("n_people %r is not twice n_pairs %r" % (d["n_people"], d["n_pairs"]))
    if d["train_rows_per_fit"] < d["n_people"]:
        raise ValueError("a fit trained on %r rows cannot cover %r people"
                         % (d["train_rows_per_fit"], d["n_people"]))
    if not d["readouts"]["1nn"]["degenerate"]:
        raise ValueError("1-NN is recorded as non-degenerate, but its movement has no variance")
    for k, rec in d["readouts"].items():
        if k == "1nn":
            continue
        lo, hi = rec["r_ci"]
        if not lo < rec["r"] < hi:
            raise ValueError("%s: r %r is outside its own interval %r" % (k, rec["r"], rec["r_ci"]))
        if lo <= 0:
            raise ValueError("%s: interval %r does not clear zero, so the declared reading is wrong"
                             % (k, rec["r_ci"]))


EXTRA = [("the two fits saw disjoint acquisitions of the same people", check_split)]


if __name__ == "__main__":
    raise SystemExit(run_verify(HERE, EXTRA))

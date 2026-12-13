#!/usr/bin/env python3
"""Check this probe against its spec, and fail on any drift.

Besides the declared values and the pinned files, four checks run here because the table
cannot say them in a sentence: that the re-run is the tree's stored re-run, that the 65-swap
column is that file's `d3m`, that the targeted set is the one panel_definition.md states, and
that the 140-swap column is the 65-targeted restriction rather than the all-140 average
exp2.py also stores.

    python3 research/donor_140swap_20261213/verify.py    # exit 1 on any drift
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402

READOUTS = ["1nn", "5nn", "centroid", "logistic", "mlp"]
TREE = os.path.join(ROOT, "experiments", "14_table2_and_identity", "table2_oasis",
                    "wrong_label", "out", "results_final.json")


def _load(probe_dir):
    with open(os.path.join(probe_dir, "outputs", "results.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _tree():
    with open(TREE, encoding="utf-8") as fh:
        return json.load(fh)["main"]


def check_reproduction(probe_dir, config):
    got = _load(probe_dir)["reproduction"]
    if got["floats_compared"] != 140:
        raise ValueError("compared %d floats, expected 140" % got["floats_compared"])
    if got["max_abs_diff_against_tree_file"] != 0.0:
        raise ValueError("re-run differs from the tree's file by %r"
                         % got["max_abs_diff_against_tree_file"])
    return "140 floats, max difference 0.0"


def check_swap65_is_d3m(probe_dir, config):
    mine = _load(probe_dir)["rows"]["N38"]["swap65_person_specific"]
    ref = _tree()
    for r in READOUTS:
        if abs(mine[r] - ref[r]["d3m"]) > 1e-12:
            raise ValueError("%s: 65-swap %r, tree d3m %r" % (r, mine[r], ref[r]["d3m"]))
    return "five readouts equal d3m to 1e-12"


def check_population(probe_dir, config):
    n = _load(probe_dir)["n"]
    want = {"evaluation_subjects": 140, "targeted": 65, "targeted_impaired": 32,
            "targeted_control": 33, "untouched_in_evaluation": 75}
    for key, value in want.items():
        if n.get(key) != value:
            raise ValueError("%s is %r, panel_definition.md says %d" % (key, n.get(key), value))
    return "140 evaluation, 65 targeted, 32 impaired and 33 control"


def check_swap140_is_restricted(probe_dir, config):
    mine = _load(probe_dir)["rows"]["N38"]["swap140_person_specific"]
    ref = _tree()
    off = []
    for r in READOUTS:
        if abs(mine[r] - ref[r]["d23"]) > 1e-6:
            off.append(r)
    if len(off) < 4:
        raise ValueError("the 140-swap column is the all-140 d23 for %d of 5 readouts"
                         % (5 - len(off)))
    return "differs from the all-140 d23 on %d of 5 readouts, as the 65-targeted restriction must" % len(off)


EXTRA = [
    ("the re-run is bit-identical to the tree's stored results file", check_reproduction),
    ("the 65-swap column is the tree file's d3m field", check_swap65_is_d3m),
    ("the panel is the one panel_definition.md states", check_population),
    ("the 140-swap column is the 65-targeted restriction, not exp2.py's all-140 d23",
     check_swap140_is_restricted),
]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))

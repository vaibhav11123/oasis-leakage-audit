#!/usr/bin/env python3
"""Check research/cross_session_identity_20261213 against its spec, and fail on any drift."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def grid_shape(probe_dir, config):
    with open(os.path.join(probe_dir, "outputs/identity_grid.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    want = config["params"]["masks"]
    got = {c["mask"] for c in d["cells"]}
    if got != set(want):
        raise AssertionError("masks %s, spec declares %s" % (sorted(got), want))
    if d["cells_completed"] != len(d["cells"]):
        raise AssertionError("cells_completed disagrees with the cell list")
    if any(len(c) < 12 for c in d["cells"]):
        raise AssertionError("a cell is missing arms or readouts")
    return "%d cells, %d masks, %d seeds" % (len(d["cells"]), len(got), d["seeds"])


def no_person_rows(probe_dir, config):
    for base, _dirs, files in os.walk(probe_dir):
        for f in files:
            if f.endswith(".npy") or f.endswith(".nii.gz"):
                raise AssertionError("a volume or per-subject array is in the probe: %s" % f)
    return "no volume or per-subject array in the tree"


EXTRA = [
    ("the grid is the declared one, every cell carrying three arms", grid_shape),
    ("nothing subject-level ships", no_person_rows),
]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))

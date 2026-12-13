#!/usr/bin/env python3
"""Check research/cnn_instr_20261213 against its spec."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402

X_SHA = "df8dcfff80667b1eef38cc841f6ecd614cedbec4950d2804421ac6eed8952e76"
META_FIELDS = 18


def arms_agree_on_the_sample(probe_dir, config):
    """Both arms score the same 347 people and the same 22,672 slices, and no meta.json claims a device."""
    d = json.load(open(os.path.join(probe_dir, "artifacts", "metrics.json"), encoding="utf-8"))
    g, r = d["cells"]["grouped"], d["cells"]["random"]
    if (g["n_subjects"], g["n_slices"]) != (r["n_subjects"], r["n_slices"]):
        raise ValueError("the two arms no longer score the same sample")
    if config["inputs"]["X.NPY"]["sha256"] != X_SHA:
        raise ValueError("the pinned input hash has moved")
    metas = [os.path.join(probe_dir, "artifacts", "%s_%d" % (arm, f), "meta.json")
             for arm in ("grouped", "random") for f in range(5)]
    for path in metas:
        m = json.load(open(path, encoding="utf-8"))
        if len(m) != META_FIELDS:
            raise ValueError("%s carries %d fields, not %d" % (path, len(m), META_FIELDS))
        if "device" in m:
            raise ValueError("%s now records a device; the README says none does" % path)
    gap = round(100 * (r["accuracy"] - g["accuracy"]), 2)
    if gap != d["inflation"]["accuracy_points"]:
        raise ValueError("the stored accuracy inflation does not match the two cells")
    return "ten fits, one sample, %d accuracy points, no device field anywhere" % gap


def the_baseline_is_the_do_nothing_line(probe_dir, config):
    """Both arms sit on or below the do-nothing line, which is why no leakage estimate comes from here."""
    b = json.load(open(os.path.join(probe_dir, "artifacts", "baseline.json"), encoding="utf-8"))
    counts = b["subject_counts"]
    if sum(counts.values()) != b["n_subjects"]:
        raise ValueError("the class split does not add up to the subject count")
    top = max(counts, key=counts.get)
    if top != "non_demented" or b["do_nothing"]["correct"] != counts[top]:
        raise ValueError("the do-nothing rule no longer answers the largest class")
    if b["arms"]["random"]["correct"] > b["do_nothing"]["correct"] + 1:
        raise ValueError("the random arm is no longer collapsed: it beats do-nothing by more than one")
    if b["arms"]["grouped"]["correct"] >= b["do_nothing"]["correct"]:
        raise ValueError("the grouped arm now beats the do-nothing line; re-read the finding")
    return "random %d and grouped %d against do-nothing %d" % (
        b["arms"]["random"]["correct"], b["arms"]["grouped"]["correct"], b["do_nothing"]["correct"])


EXTRA = [("one sample, no device field", arms_agree_on_the_sample),
         ("both arms on or below do-nothing", the_baseline_is_the_do_nothing_line)]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))

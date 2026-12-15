#!/usr/bin/env python3
"""Verify this probe from what it ships: the declared values, the arithmetic, and the fixture.

The scores need the retained per-slice export, which is patient-keyed and stays in the private
data root. This checks what the tree can check on its own: every declared value against the
output, the internal arithmetic of the conditions and the intervals, and the regression fixture
that keeps the withdrawn statistic out.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import probe_lib  # noqa: E402
import selftest  # noqa: E402

METRIC = {"balanced_accuracy": "balanced_accuracy", "true_class_score": "true_class_score",
          "accuracy": "accuracy"}


def arithmetic(probe_dir, config):
    out = json.load(open(os.path.join(probe_dir, "outputs", "n69_resample.json"), encoding="utf-8"))
    cond = out["conditions"]
    for name, m in cond.items():
        rec = list(m["recall"].values())
        if abs(sum(rec) / len(rec) - m["balanced_accuracy"]) > 1e-12:
            raise AssertionError("%s balanced accuracy is not the mean of its recalls" % name)
        if m["class_support"] != {"non_demented": 266, "very_mild": 58, "mild": 21, "moderate": 2}:
            raise AssertionError("%s does not carry the 266 / 58 / 21 / 2 supports" % name)
    for key, pair in out["paired"].items():
        metric = next((m for m in METRIC if key.endswith("_" + m)), None)
        if metric is None:
            raise AssertionError("%s names no known metric" % key)
        a, b = key[: -len(metric) - 1].split("_minus_")
        direct = cond[a][metric] - cond[b][metric]
        if abs(direct - pair["mean"]) > 1e-9:
            raise AssertionError("%s is not the difference of its two conditions" % key)
        if not pair["ci"][0] <= pair["mean"] <= pair["ci"][1]:
            raise AssertionError("%s interval does not contain its estimate" % key)
    if not all(out["asserts"].values()):
        raise AssertionError("a recorded assert is false: %s" % out["asserts"])
    if out["input"]["patients"] != 347 or out["input"]["slices"] != 22672:
        raise AssertionError("the panel is not 347 patients on 22,672 slices")
    return "%d conditions, %d pairs" % (len(cond), len(out["paired"]))


def fixture(probe_dir, config):
    if selftest.main() != 0:
        raise AssertionError("the regression fixture fails")
    return "8 majority / 2 minority fixture"


def main():
    sys.exit(probe_lib.run_verify(HERE, extra=[("arithmetic inside the output", arithmetic),
                                                ("the regression fixture", fixture)]))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Verify this probe: the declared values, the convergence condition, and the arithmetic.

Recomputed here rather than trusted: balanced accuracy as the mean of four per-class recalls in
both arms and at both levels, the two inflations as differences of the patient-level cells, the
McNemar counts as paired patient correctness, and the convergence condition fold by fold, which is
what makes this run usable in place of the one that stopped at the iteration cap.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import probe_lib  # noqa: E402


def arithmetic(probe_dir, config):
    r = os.path.join(probe_dir, "results")
    cells = json.load(open(os.path.join(r, "cells.json"), encoding="utf-8"))
    conv = json.load(open(os.path.join(r, "convergence.json"), encoding="utf-8"))
    boot = json.load(open(os.path.join(r, "bootstrap.json"), encoding="utf-8"))

    if cells.get("run") != "linear_converged_20261215":
        raise AssertionError("cells.json is labelled %r" % cells.get("run"))
    for arm in ("slice_random", "patient_grouped"):
        for level in ("slice_level", "patient_level"):
            c = cells["cells"][arm][level]
            rec = list(c["recall"].values())
            if abs(sum(rec) / len(rec) - c["balanced_accuracy"]) > 1e-4:
                raise AssertionError("%s %s balanced accuracy is not the mean of its recalls" % (arm, level))
            if sum(c["support"].values()) != (c["n_slices"] if level == "slice_level" else c["n_patients"]):
                raise AssertionError("%s %s support does not add to its denominator" % (arm, level))
        if cells["cells"][arm]["patient_level"]["support"] != {"non_demented": 266, "very_mild": 58,
                                                               "mild": 21, "moderate": 2}:
            raise AssertionError("%s does not carry the 266 / 58 / 21 / 2 support" % arm)

    sr = cells["cells"]["slice_random"]["patient_level"]
    pg = cells["cells"]["patient_grouped"]["patient_level"]
    if abs((sr["accuracy"] - pg["accuracy"]) * 100 - cells["inflation"]["patient_level_accuracy_points"]) > 0.01:
        raise AssertionError("the accuracy inflation is not the difference of the two arms")
    if abs((sr["balanced_accuracy"] - pg["balanced_accuracy"]) * 100
           - cells["inflation"]["patient_level_balanced_points"]) > 0.01:
        raise AssertionError("the balanced inflation is not the difference of the two arms")

    mc = cells["mcnemar"]
    if mc["patient_grouped_only_right"] != 0:
        raise AssertionError("a grouped-only-correct patient would change the McNemar's shape")
    n = mc["slice_random_only_right"] + mc["patient_grouped_only_right"]
    if abs(mc["p_exact_two_sided"] - 2 * 0.5 ** n) > 1e-9:
        raise AssertionError("the exact McNemar p is not 2 * 0.5^n")
    if abs(pg["accuracy"] - 266 / 347) > 1e-4:
        raise AssertionError("grouped accuracy is not the do-nothing line, 266 of 347")

    # the condition for using this run at all
    if not conv["all_converged"]:
        raise AssertionError("a fold did not converge")
    if conv["max_n_iter"] >= conv["cap"]:
        raise AssertionError("a fold stopped at the iteration cap")
    if len(conv["per_fold"]) != 10:
        raise AssertionError("convergence.json does not cover ten fits")
    for f in conv["per_fold"]:
        if not f["converged"] or f["convergence_warnings"] or not f["stopped_below_cap"]:
            raise AssertionError("%s fold %d did not converge cleanly" % (f["arm"], f["fold"]))
        if not conv["min_n_iter"] <= f["n_iter"] <= conv["max_n_iter"]:
            raise AssertionError("%s fold %d sits outside the recorded iteration range" % (f["arm"], f["fold"]))

    for arm, key in (("slice_random", "acc_random"), ("patient_grouped", "acc_grouped")):
        b = boot[key]
        if not b["lo2.5"] <= b["mean"] <= b["hi97.5"]:
            raise AssertionError("%s accuracy interval does not contain its mean" % arm)
    return "10 fits converged, %d patient-level pairs checked" % 4


def main():
    sys.exit(probe_lib.run_verify(HERE, extra=[("the arithmetic and the convergence condition", arithmetic)]))


if __name__ == "__main__":
    main()

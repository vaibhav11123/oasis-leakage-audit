#!/usr/bin/env python3
"""Check this probe against its spec, and fail on any drift.

Two checks run beyond the declared values: that the two methods' profiles really disagree (a
later run that made them agree would change the finding), and that the cells are the rebuild's
values rather than the published model's.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def check_disagreement(probe_dir, config):
    for arm in ("random", "grouped"):
        with open(os.path.join(probe_dir, "outputs", "saliency_%s.json" % arm), encoding="utf-8") as fh:
            d = json.load(fh)
        g = d["gradient"]["band_range"]
        o = d["occlusion"]["band_range"]
        if (g[1] / g[0]) > 1.5:
            raise ValueError("%s: gradient profile is no longer flat (%.4f to %.4f)" % (arm, g[0], g[1]))
        if (o[1] / o[0]) < 2.0:
            raise ValueError("%s: occlusion profile is no longer peaked (%.4f to %.4f)" % (arm, o[0], o[1]))
        if d["band_share_correlation"] > -0.2:
            raise ValueError("%s: the two profiles no longer disagree (r %r)"
                             % (arm, d["band_share_correlation"]))
        if len(d["positions"]) != 16:
            raise ValueError("%s: %d positions, expected 16 from the every-fourth sample"
                             % (arm, len(d["positions"])))
        sat = d["saturation"]
        if sat["mean_max_prob"] > 0.95 or sat["frac_above_0_99"] > 0.5:
            raise ValueError("%s: outputs are now saturated (mean max %r, above 0.99 %r), so the "
                             "spec's account of the disagreement no longer holds"
                             % (arm, sat["mean_max_prob"], sat["frac_above_0_99"]))
    return "gradient flat, occlusion peaked, profiles anti-correlated, outputs not saturated"


def check_cells(probe_dir, config):
    with open(os.path.join(probe_dir, "outputs", "cells.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    if abs(d["cells"]["slice_random"]["accuracy"] - 0.8703) > 1e-9:
        raise ValueError("slice-random accuracy is not the rebuild's 0.8703")
    if abs(d["cells"]["patient_grouped"]["balanced_accuracy"] - 0.3312) > 1e-9:
        raise ValueError("patient-grouped balanced accuracy is not the rebuild's 0.3312")
    return "cells are the rebuild's, not the published model's"


EXTRA = [("the two attribution methods disagree", check_disagreement),
         ("the cells are the audit's rebuild", check_cells)]


if __name__ == "__main__":
    raise SystemExit(run_verify(HERE, EXTRA))

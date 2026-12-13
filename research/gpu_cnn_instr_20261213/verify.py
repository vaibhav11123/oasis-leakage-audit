#!/usr/bin/env python3
"""Check research/gpu_cnn_instr_20261213 against its spec."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402

X_SHA = "df8dcfff80667b1eef38cc841f6ecd614cedbec4950d2804421ac6eed8952e76"


def the_device_claim_holds(probe_dir, config):
    """The device is not a variable: the CPU cell sits inside the GPU runs' own range."""
    d = json.load(open(os.path.join(probe_dir, "artifacts", "metrics_gpu.json"), encoding="utf-8"))
    cmp = config["device_comparison"]
    gpu = [r["grouped_accuracy"] for r in cmp["gpu_runs"]]
    lo, hi = min(gpu), max(gpu)
    cpu = cmp["cpu"]["grouped_accuracy"]
    if not (lo <= cpu <= hi):
        raise ValueError("the CPU grouped accuracy no longer falls inside the GPU runs' range")
    if round(100 * (hi - lo), 2) != cmp["gpu_range_accuracy_points"]:
        raise ValueError("the stored GPU range does not match the three runs")
    if d["cells"]["grouped"]["accuracy"] != cmp["gpu_runs"][2]["grouped_accuracy"]:
        raise ValueError("this run's grouped accuracy does not match the metrics file")
    if config["inputs"]["X.NPY"]["sha256"] != X_SHA:
        raise ValueError("the pinned input hash has moved")
    metas = [os.path.join(probe_dir, "artifacts", "%s_%d" % (a, f), "meta.json")
             for a in ("grouped", "random") for f in range(5)]
    for path in metas:
        m = json.load(open(path, encoding="utf-8"))
        if m.get("device") != "cuda" or m.get("gpu_name") != "Tesla T4":
            raise ValueError("%s does not record cuda on a Tesla T4" % path)
    return "cpu %.4f inside gpu %.4f to %.4f, %.2f points apart" % (cpu, lo, hi, 100 * (hi - lo))


EXTRA = [("the device is not a variable", the_device_claim_holds)]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))

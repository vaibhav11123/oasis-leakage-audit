#!/usr/bin/env python3
"""Recompute the AC-PC distance from the public AFIDs-OASIS annotations.

Reads the 138 fcsv files under afids_release/ (afids/AFIDs-OASIS at 85b1aad, fetched
2026-12-13), takes the AC and PC landmarks from each subject's ground-truth file, and writes
outputs/acpc.json with the three definitions the row's denominator could have meant.

    python3 research/anatomy_afids_20261213/acpc.py [--out DIR]
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def parse(path):
    out = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("#") or not line.strip():
            continue
        c = line.rstrip("\n").split(",")
        if len(c) < 13:
            continue
        out[c[12].strip()] = (float(c[1]), float(c[2]), float(c[3]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()

    gt = {}
    for f in glob.glob(os.path.join(HERE, "afids_release", "derivatives",
                                    "afids_groundtruth", "**", "*.fcsv"), recursive=True):
        gt[os.path.basename(os.path.dirname(os.path.dirname(f)))] = parse(f)
    if len(gt) != 30:
        sys.exit("expected 30 ground-truth files, found %d" % len(gt))

    with open(os.path.join(HERE, "delivered", "afids_overlap.csv"), newline="",
              encoding="utf-8") as fh:
        import csv
        overlap = {r["oasis_id"]: r for r in csv.DictReader(fh)}
    def oas(sub):
        return "OAS1_" + sub.split("-")[1]
    in_export = sorted(s for s in gt
                       if overlap.get(oas(s), {}).get("in_export") == "yes")

    def stats(subs, fn):
        v = [fn(gt[s]) for s in subs]
        return {"n": len(v), "mean_mm": round(statistics.mean(v), 3),
                "sd_mm": round(statistics.stdev(v), 3)}

    d3 = lambda d: math.dist(d["AC"], d["PC"])
    d2 = lambda d: math.dist(d["AC"][:2], d["PC"][:2])
    out = {
        "source": "afids/AFIDs-OASIS @ 85b1aad, derivatives/afids_groundtruth",
        "all_30_3d": stats(sorted(gt), d3),
        "in_export_27_3d": stats(in_export, d3),
        "in_export_27_axial": stats(in_export, d2),
        "all_30_axial": stats(sorted(gt), d2),
    }
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "acpc.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s" % path)
    for k in ("all_30_3d", "in_export_27_3d", "in_export_27_axial"):
        print("%-18s n=%d mean %.3f sd %.3f" % (k, out[k]["n"], out[k]["mean_mm"],
                                                out[k]["sd_mm"]))


if __name__ == "__main__":
    main()

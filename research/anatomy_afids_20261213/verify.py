#!/usr/bin/env python3
"""Check research/anatomy_afids_20261213 against its spec, and fail on any drift.

The declared values in spec.md are checked by probe_lib against outputs/anatomy_summary.json,
and every file under delivered/ must still match the sha256 pinned in config.json, so the
delivery cannot be edited in place.

The extra checks below assert the two things the value table cannot say: that the three CSVs
are the shape the page's denominators name, and that the two defects the probe records are
still the defects it recorded (P28's definition, and P37's contradiction).

    python3 research/anatomy_afids_20261213/verify.py    # exit 1 on any drift
"""
from __future__ import annotations

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def rows(probe_dir, name):
    with open(os.path.join(probe_dir, "delivered", name), newline="",
              encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def shape(probe_dir, config):
    """The denominators the page names must be the row counts of the delivered files."""
    overlap = rows(probe_dir, "afids_overlap.csv")
    spread = rows(probe_dir, "afids_landmark_spread.csv")
    shift = rows(probe_dir, "head_placement_shift.csv")
    want = {"afids_overlap.csv": 30, "afids_landmark_spread.csv": 32,
            "head_placement_shift.csv": 327}
    got = {"afids_overlap.csv": len(overlap), "afids_landmark_spread.csv": len(spread),
           "head_placement_shift.csv": len(shift)}
    if got != want:
        raise ValueError("row counts %r, the page's denominators are %r" % (got, want))
    if sum(1 for r in overlap if r["in_export"] == "yes") != 27:
        raise ValueError("the overlap file no longer has 27 subjects in the export")
    if len({r["subject"] for r in shift}) != 327:
        raise ValueError("the placement file has repeated subjects")
    return "30 / 32 / 327 rows, 27 in the export"


def p28_definition(probe_dir, config):
    """58 and 26 are displacement from zero. From the mean they are 56 and 22."""
    import json
    with open(os.path.join(probe_dir, "outputs", "anatomy_summary.json"),
              encoding="utf-8") as fh:
        p = json.load(fh)["placement"]
    zero, centred = (round(p["share_ge9_indices"]), round(p["share_ge18_indices"])), \
                    (round(p["share_ge9_from_mean"]), round(p["share_ge18_from_mean"]))
    if zero != (58, 26) or centred != (56, 22):
        raise ValueError("shares moved: from zero %r, from the mean %r" % (zero, centred))
    return "from zero 58/26, from the mean 56/22"


def p37_contradiction(probe_dir, config):
    """Five of the 27 annotated subjects are among the 20 without a complete series."""
    import json
    with open(os.path.join(probe_dir, "outputs", "anatomy_summary.json"),
              encoding="utf-8") as fh:
        s = json.load(fh)["series"]
    if (s["incomplete_series"], s["annotated_incomplete"]) != (20, 5):
        raise ValueError("series counts moved: %r" % (s,))
    return "20 incomplete, 5 of them annotated"


def afids_release_intact(probe_dir, config):
    """The 138 public annotation files still hash to the manifest, and there are 138 of them."""
    import hashlib
    base = os.path.join(probe_dir, "afids_release")
    manifest = os.path.join(base, "SHA256SUMS")
    if not os.path.exists(manifest):
        raise ValueError("no afids_release/SHA256SUMS")
    n = 0
    for line in open(manifest, encoding="utf-8"):
        want, _, rel = line.strip().partition("  ")
        path = os.path.join(base, rel)
        if not os.path.exists(path):
            raise ValueError("missing annotation file %s" % rel)
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if h != want:
            raise ValueError("annotation file changed: %s" % rel)
        n += 1
    if n != 138:
        raise ValueError("manifest lists %d files, expected 138" % n)
    return "138 files match the manifest"


EXTRA = [
    ("the public AFIDs release is intact", afids_release_intact),
    ("the delivered files have the row counts the page names", shape),
    ("P28's 58 and 26 are displacement from zero, not from the mean", p28_definition),
    ("P37's 'none of them annotated' is contradicted: 5 of the 20 are annotated",
     p37_contradiction),
]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))

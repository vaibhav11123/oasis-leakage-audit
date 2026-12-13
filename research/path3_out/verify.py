#!/usr/bin/env python3
"""Check research/path3_out against its spec, and fail on any drift.

The table covers the three effects, the vote counts, the sign-flip and the reference
distributions. One thing it cannot say is checked as an extra: that the intervals in
`results.json` are the ones in `recomputed.json`, which is what the correction block claims.

    python3 research/path3_out/verify.py
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def intervals_agree(probe_dir, config):
    with open(os.path.join(probe_dir, "delivered", "results.json"), encoding="utf-8") as fh:
        res = json.load(fh)
    with open(os.path.join(probe_dir, "delivered", "recomputed.json"), encoding="utf-8") as fh:
        rec = json.load(fh)
    for key in ("effect_all65", "effect_direction_matched", "effect_not_matched"):
        if res[key]["ci"] != rec[key]["ci"]:
            raise AssertionError("%s: results.json %r, recomputed.json %r"
                                 % (key, res[key]["ci"], rec[key]["ci"]))
        if res[key]["mean"] != rec[key]["mean"]:
            raise AssertionError("%s: point estimates differ between the two files" % key)
    before = res["corrections"]["before"]
    after = res["corrections"]["after"]
    for key in ("effect_direction_matched", "effect_not_matched"):
        if before[key] == after[key]:
            raise AssertionError("%s: the correction block records no change" % key)
        if after[key] != rec[key]["ci"]:
            raise AssertionError("%s: the correction's 'after' is not recomputed.json" % key)
    return "3 intervals equal recomputed.json, correction block consistent"


EXTRA = [("results.json intervals are recomputed.json's", intervals_agree)]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))

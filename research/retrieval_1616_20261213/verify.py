#!/usr/bin/env python3
"""Check this probe against its spec, and fail on any drift."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def check_rows(probe_dir, config):
    with open(os.path.join(probe_dir, "outputs", "his_script_results.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    want = {"self_only_excluded": 21165,
            "self_and_own_immediate_positions_excluded": 21154,
            "different_series_same_visit_matched_index_hits": 20878,
            "within_series_queries": 21167}
    for k, v in want.items():
        if d.get(k) != v:
            raise ValueError("%s is %r, expected %r" % (k, d.get(k), v))
    if d["self_only_identity_ties"] or d["different_series_same_visit_matched_index_ties"]:
        raise ValueError("ties appeared, so the hit rule now matters")
    return "all three rows land on the documented counts with no ties"


EXTRA = [("the three rows land on the documented counts", check_rows)]


if __name__ == "__main__":
    raise SystemExit(run_verify(HERE, EXTRA))

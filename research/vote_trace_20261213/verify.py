#!/usr/bin/env python3
"""Check this probe against its spec, and fail on any drift."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def check_arms(probe_dir, config):
    with open(os.path.join(probe_dir, "outputs", "vote_trace.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    tot = d["arm_totals_changed_class_votes"]
    ret = d["retained_terms"]
    for arm in ("recorded", "unrelated"):
        if tot[arm] != ret[arm]:
            raise ValueError("%s arm is %r, retained %r" % (arm, tot[arm], ret[arm]))
    if tot["own65"] != ret["own"]:
        raise ValueError("the 65-target arm is %r, so the retained 224 is a different arm"
                         % tot["own65"])
    if tot["own"] == tot["own65"]:
        raise ValueError("the 140-swap and 65-target arms are identical, so the arm identity is lost")
    if d["tie_at_cutoff_targets"] != 0:
        raise ValueError("ties appeared at the fifth neighbour, so the tie rule now matters")
    return "the retained totals reproduce and the 224 is the 65-target swap"


EXTRA = [("the arm totals reproduce and the retained 224 is identified", check_arms)]


if __name__ == "__main__":
    raise SystemExit(run_verify(HERE, EXTRA))

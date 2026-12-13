#!/usr/bin/env python3
"""Check this probe against its spec, and fail on any drift."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def check_decomposition(probe_dir, config):
    with open(os.path.join(probe_dir, "outputs", "vote_decomposition.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    if not d["recomputed"]:
        raise ValueError("the output no longer declares itself a recomputation")
    if d["n_targeted"] != 140:
        raise ValueError("n_targeted is %r, expected 140" % d["n_targeted"])
    t = d["targeted_65"]
    if abs(t["own_votes_mean_65"] + t["other_votes_mean_65"] - 5 * t["movement_mean_65"]) > 1e-6:
        raise ValueError("own plus gallery votes no longer sum to five times the movement")
    if t["own_votes_mean_65"] < 1.5:
        raise ValueError("the own-row share collapsed to %r, so the reading changes"
                         % t["own_votes_mean_65"])
    return "own rows carry the movement, and the votes sum to it"


EXTRA = [("the decomposition is a recomputation and its parts sum to the movement", check_decomposition)]


if __name__ == "__main__":
    raise SystemExit(run_verify(HERE, EXTRA))

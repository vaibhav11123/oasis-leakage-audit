#!/usr/bin/env python3
"""Check research/mask_control_sealed_20261213 against its spec."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def verdict_is_mixed(probe_dir, config):
    """The sealed rule's third branch is the whole finding: no claim either way."""
    d = json.load(open(os.path.join(probe_dir, "results", "sealed_out.json"), encoding="utf-8"))
    if not d["verdict"].startswith("mixed"):
        raise ValueError("the verdict is no longer mixed: %r" % d["verdict"])
    for fill in ("zero", "blur"):
        cell = d["fill"][fill]
        if not cell["excludes_zero"]:
            raise ValueError("%s fill no longer excludes zero in the own-greater direction" % fill)
        if cell["own_exceeds_null_p97_5"]:
            raise ValueError("%s fill now clears the random-mask floor, which would be the second "
                             "branch of the sealed rule and a different finding" % fill)
    return "both fills exclude zero and neither clears the floor"


def superseded_is_labelled(probe_dir, config):
    """The slice-level pass is a record, never a result."""
    name = "sealed_out_slice_level_superseded.json"
    if not os.path.exists(os.path.join(probe_dir, "results", name)):
        raise ValueError("%s is missing; the superseded pass must stay on record" % name)
    d = json.load(open(os.path.join(probe_dir, "results", name), encoding="utf-8"))
    # The slice-level pass has one row per slice, so its pair count equals its slice count; the
    # shipped pass has one row per subject. That is the difference the name records.
    if d.get("n_pairs") != d.get("n_slices"):
        raise ValueError("%s no longer looks like the slice-level pass" % name)
    shipped = json.load(open(os.path.join(probe_dir, "results", "sealed_out.json"), encoding="utf-8"))
    if shipped.get("unit") != "participant":
        raise ValueError("the shipped pass is no longer at the participant level")
    return "the slice-level pass is present and labelled superseded"


EXTRA = [("the sealed rule returns mixed", verdict_is_mixed),
         ("the superseded pass is on record", superseded_is_labelled)]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
